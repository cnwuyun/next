#!/usr/bin/env node
// 販売注文取込エージェント CLI（Fusion 外・Basic 認証で Fusion REST を直結）
//
// Codex などのエージェントから呼び出すことを前提に、機械可読な出力と終了コードを提供する。
// 使い方:
//   node src/cli.mjs validate --file data/so-0348.json --json
//   node src/cli.mjs preview  --file data/so-0348.json --json
//   node src/cli.mjs register --file data/so-0348.json --approve --json
//   node src/cli.mjs readback --order-key <OrderKey> --json
//
// 終了コード: 0 成功/プレビュー, 1 入力・設定エラー, 2 業務エラー/重複, 3 部分成功,
//             4 認証・権限, 5 通信/タイムアウト, 6 承認不足（--approve なし）

import fs from 'node:fs';
import path from 'node:path';
import { loadConfig } from './config.mjs';
import { createFusionClient } from './fusion-client.mjs';
import { validateOrder, formatValidationTable } from './validation.mjs';
import { registerSalesOrder, readbackSalesOrder, buildReport } from './register.mjs';
import { ensureCustomer, ensureItems, formatMasterReport } from './master-data.mjs';

const USAGE = `使い方:
  node src/cli.mjs validate --file <注文JSON>
  node src/cli.mjs preview  --file <注文JSON>
  node src/cli.mjs create-master --file <注文JSON> --approve
  node src/cli.mjs register --file <注文JSON> --approve
  node src/cli.mjs readback --order-key <OrderKey>

オプション:
  --file <path>      注文データ（JSON）。必須。相対パスはカレントディレクトリ基準。"-" で標準入力
  --out <path>       結果 JSON の書き出し先（エージェント向け）
  --approve          登録・作成 API（POST）の実行を承認する。未指定なら照会と予定表示のみ
  --append-lines     既存の同一番号受注（下書き）に明細のみを追記する
  --dry-run          register をプレビューとして実行する（書き込みなし）
  --order-key <key>  読み戻し対象の受注キー
  --json             結果を JSON で出力（標準出力は JSON のみ、人間向け文言は標準エラー）
  --quiet            人間向けメッセージを抑制する
  --help             このメッセージ

必須の環境変数:
  FUSION_HOST            対象 Fusion のホスト（例: https://<instance>.fa.oraclecloud.com）
  FUSION_BASIC_AUTH_FILE Basic 認証情報ファイル（リポジトリ外を推奨）、または
  FUSION_BASIC_USER / FUSION_BASIC_PASSWORD

終了コード: 0 成功/プレビュー, 1 入力・設定, 2 業務エラー/重複, 3 部分成功, 4 認証, 5 通信/タイムアウト, 6 承認不足`;

class CliError extends Error {
  constructor(message, { failureClass = 'input', exitCode = 1, stage, nextAction } = {}) {
    super(message);
    this.failureClass = failureClass;
    this.exitCode = exitCode;
    this.stage = stage;
    this.nextAction = nextAction;
  }
}

function parseArgs(argv) {
  const args = { command: argv[0] || '', file: '', approve: false, json: false };
  for (let i = 1; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === '--file') args.file = argv[++i];
    else if (a === '--out') args.out = argv[++i];
    else if (a === '--approve') args.approve = true;
    else if (a === '--customer-name') args.customerName = argv[++i];
    else if (a === '--buying-party-id') args.buyingPartyId = argv[++i];
    else if (a === '--ship-to-address-id') args.shipToAddressId = argv[++i];
    else if (a === '--ship-to-site-id') args.shipToSiteId = argv[++i];
    else if (a === '--bill-to-address-id') args.billToAddressId = argv[++i];
    else if (a === '--bill-to-site-use-id') args.billToSiteUseId = argv[++i];
    else if (a === '--bill-to-customer-account-id') args.billToCustomerAccountId = argv[++i];
    else if (a === '--pricing-strategy-id') args.pricingStrategyId = argv[++i];
    else if (a === '--pricing-segment-code') args.pricingSegmentCode = argv[++i];
    else if (a === '--currency') args.currency = argv[++i];
    else if (a === '--append-lines') args.appendLines = true;
    else if (a === '--dry-run') args.dryRun = true;
    else if (a === '--order-key') args.orderKey = argv[++i];
    else if (a === '--json') args.json = true;
    else if (a === '--quiet') args.quiet = true;
    else if (a === '--help' || a === '-h') args.help = true;
    else throw new CliError(`不明な引数です: ${a}`, { failureClass: 'input' });
  }
  return args;
}

// 人間向けメッセージ。--json 時は標準出力を汚さないよう標準エラーへ出す
function note(args, message) {
  if (args.quiet) return;
  if (args.json) console.error(message);
  else console.log(message);
}

function writeOut(args, payload) {
  if (!args.out) return null;
  const resolved = path.resolve(process.cwd(), args.out);
  fs.mkdirSync(path.dirname(resolved), { recursive: true });
  fs.writeFileSync(resolved, JSON.stringify(payload, null, 2), 'utf8');
  return resolved;
}

// 結果を出力する。--json で --out 併用時は標準出力に要約のみを返す
function emit(args, payload, humanText) {
  const outPath = writeOut(args, payload);
  if (args.json) {
    if (outPath) {
      console.log(JSON.stringify({ status: payload.status ?? 'ok', out: outPath }, null, 2));
    } else {
      console.log(JSON.stringify(payload, null, 2));
    }
    return;
  }
  if (humanText && !args.quiet) console.log(humanText);
  if (outPath && !args.quiet) console.log(`結果ファイル: ${outPath}`);
}

function applyOverrides(order, args) {
  // 技術検証時など、環境側マスタに合わせてヘッダーを差し替える
  if (args.customerName) order.header.customer = args.customerName;
  if (args.buyingPartyId) order.header.buyingPartyId = Number(args.buyingPartyId);
  if (args.shipToAddressId) order.header.shipToAddressId = Number(args.shipToAddressId);
  if (args.shipToSiteId) order.header.shipToSiteId = Number(args.shipToSiteId);
  if (args.billToAddressId) order.header.billToAddressId = Number(args.billToAddressId);
  if (args.billToSiteUseId) order.header.billToSiteUseId = Number(args.billToSiteUseId);
  if (args.billToCustomerAccountId) {
    order.header.billToCustomerAccountId = Number(args.billToCustomerAccountId);
  }
  if (args.pricingStrategyId) order.header.pricingStrategyId = Number(args.pricingStrategyId);
  if (args.pricingSegmentCode) order.header.pricingSegmentCode = args.pricingSegmentCode;
  if (args.currency) order.header.currency = args.currency;
  return order;
}

function readOrder(file) {
  if (!file) {
    throw new CliError('--file <注文JSON> を指定してください。', { failureClass: 'input' });
  }
  if (file === '-') {
    try {
      return { order: JSON.parse(fs.readFileSync(0, 'utf8')), resolved: '<stdin>' };
    } catch {
      throw new CliError('標準入力の JSON を解析できません。', { failureClass: 'input' });
    }
  }
  const resolved = path.resolve(process.cwd(), file);
  if (!fs.existsSync(resolved)) {
    throw new CliError(`注文データが見つかりません: ${resolved}`, { failureClass: 'input' });
  }
  try {
    return { order: JSON.parse(fs.readFileSync(resolved, 'utf8')), resolved };
  } catch {
    throw new CliError(`注文データの JSON を解析できません: ${resolved}`, { failureClass: 'input' });
  }
}

function makeClient(config) {
  return createFusionClient({
    baseUrl: config.baseUrl,
    crmBaseUrl: config.crmBaseUrl,
    user: config.user,
    password: config.password,
    timeoutMs: config.timeoutMs,
  });
}

function classifyHttpFailure(httpStatus) {
  if (httpStatus === 401 || httpStatus === 403) return { failureClass: 'auth', exitCode: 4 };
  if (httpStatus === 408 || httpStatus === 504) return { failureClass: 'transport', exitCode: 5 };
  return { failureClass: 'fusion_api', exitCode: 2 };
}

async function main(args) {
  if (!args.command || args.help || args.command.startsWith('-') || args.command === 'help') {
    console.log(USAGE);
    return 0;
  }

  if (args.command === 'validate') {
    const { order, resolved } = readOrder(args.file);
    const result = validateOrder(order);
    emit(
      args,
      { status: result.ok ? 'valid' : 'invalid', file: resolved, ...result },
      [`入力ファイル: ${resolved}`, formatValidationTable(order, result)].join('\n')
    );
    return result.ok ? 0 : 1;
  }

  if (args.command === 'preview' || args.command === 'register') {
    const config = loadConfig();
    const { order, resolved } = readOrder(args.file);
    applyOverrides(order, args);
    const client = makeClient(config);
    const isPreview = args.command === 'preview' || args.dryRun === true;
    const approve = !isPreview && args.approve === true;

    if (!isPreview && !args.approve) {
      note(args, '--approve が指定されていないため、登録は行いません（プレビューのみ）。');
    }
    const result = await registerSalesOrder(order, client, {
      approve,
      sourceSystem: config.sourceSystem,
      transactionType: config.transactionType,
      appendLines: args.appendLines,
    });

    const payload = {
      file: resolved,
      host: config.host,
      approvalRequired: !isPreview && !args.approve,
      ...result,
    };
    note(args, `対象環境: ${config.host}（認証情報: ${config.authSource}）`);
    note(args, `入力ファイル: ${resolved}`);
    emit(args, payload, buildReport(result, order));

    if (result.status === 'registered' || result.status === 'preview') {
      return payload.approvalRequired ? 6 : 0;
    }
    if (result.status === 'registered-partial') return 3;
    if (result.status === 'error') {
      return classifyHttpFailure(result.httpStatus).exitCode;
    }
    return 2;
  }

  if (args.command === 'create-master') {
    const config = loadConfig();
    const { order, resolved } = readOrder(args.file);
    const client = makeClient(config);
    const approve = args.approve;

    if (!approve) note(args, '--approve が指定されていないため、作成は行いません（照会・予定のみ）。');
    const customerResult = await ensureCustomer(client, order.customerMaster || { name: order.header.customer }, { approve });
    const itemResults = await ensureItems(client, order, { approve });

    note(args, `対象環境: ${config.host}（認証情報: ${config.authSource}）`);
    note(args, `入力ファイル: ${resolved}`);
    emit(
      args,
      { file: resolved, host: config.host, approvalRequired: !approve, customer: customerResult, items: itemResults },
      formatMasterReport(customerResult, itemResults)
    );
    const failed = customerResult.status === 'error' || (itemResults || []).some((r) => r.status === 'error');
    if (!approve) return 6;
    return failed ? 2 : 0;
  }

  if (args.command === 'readback') {
    if (!args.orderKey) throw new CliError('--order-key を指定してください。', { failureClass: 'input' });
    const config = loadConfig();
    const client = makeClient(config);
    const readback = await readbackSalesOrder(client, args.orderKey);
    const human = readback.ok
      ? [
          `受注キー: ${readback.OrderKey}`,
          `ステータス: ${readback.StatusCode ?? '未取得'}${readback.SubmissionStatus ? ` / ${readback.SubmissionStatus}` : ''}`,
          `合計: ${readback.OrderedTotal ?? '未取得'} ${readback.TransactionalCurrencyCode || ''}`.trim(),
          `明細件数: ${readback.lineCount}`,
        ].join('\n')
      : `読み戻し失敗（HTTP ${readback.httpStatus}）: ${readback.detail}`;
    emit(args, { status: readback.ok ? 'ok' : 'error', host: config.host, ...readback }, human);
    if (readback.ok) return 0;
    return classifyHttpFailure(readback.httpStatus).exitCode;
  }

  throw new CliError(`不明なコマンドです: ${args.command}`, { failureClass: 'input', nextAction: '--help で使い方を確認してください。' });
}

let parsedArgs = { json: false, quiet: false };
Promise.resolve()
  .then(() => {
    parsedArgs = parseArgs(process.argv.slice(2));
    return main(parsedArgs);
  })
  .then((code) => process.exit(code))
  .catch((e) => {
    const message = e.message || String(e);
    let failureClass = e.failureClass;
    let exitCode = e.exitCode;
    if (!failureClass) {
      if (/fetch failed|ECONN|ETIMEDOUT|ENOTFOUND|timeout|aborted/i.test(message)) {
        failureClass = 'transport';
        exitCode = 5;
      } else if (/FUSION_HOST|FUSION_BASIC|認証情報/i.test(message)) {
        failureClass = 'configuration';
        exitCode = 1;
      } else {
        failureClass = 'input';
        exitCode = 1;
      }
    }
    const payload = {
      status: 'error',
      failureClass,
      message,
      ...(e.stage ? { stage: e.stage } : {}),
      ...(e.nextAction ? { nextAction: e.nextAction } : {}),
    };
    if (parsedArgs.json) console.log(JSON.stringify(payload, null, 2));
    console.error(`エラー: ${message}`);
    process.exit(exitCode);
  });
