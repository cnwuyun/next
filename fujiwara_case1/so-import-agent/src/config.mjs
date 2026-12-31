// 実行環境と認証情報の読み込み。
// 認証情報は環境変数、またはユーザーが用意したファイルから実行時に読み込む。
// 値はログ・標準出力・例外メッセージに一切出さない。
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));

// so-import-agent/src -> project/fujiwara_case1
export const PROJECT_ROOT = path.resolve(HERE, '..', '..');

export const BASE_PATH = '/fscmRestApi/resources/latest';
// 得意先（CX アカウント）用 API
export const CRM_BASE_PATH = '/crmRestApi/resources/latest';

// 環境ごとに異なる値はハードコードせず、環境変数で上書きする
export const SOURCE_SYSTEM = 'LEG1';

// Order Hub の取引タイプは Fusion 側マスタ値（帳票の項目ではない）
export const TRANSACTION_TYPE = 'ORDER';

// 認証ファイルの既定はカレントディレクトリ（リポジトリ外を推奨）
const DEFAULT_AUTH_FILE = path.resolve(process.cwd(), 'basic auth.txt');

// 認証ファイルが Git 管理下にある場合は警告する（値は出力しない）
function warnIfInsideRepository(file) {
  let dir = path.dirname(path.resolve(file));
  for (;;) {
    if (fs.existsSync(path.join(dir, '.git'))) {
      console.error(
        '警告: 認証情報ファイルがリポジトリ内にあります。FUSION_BASIC_AUTH_FILE をリポジトリ外へ移してください。'
      );
      return;
    }
    const parent = path.dirname(dir);
    if (parent === dir) return;
    dir = parent;
  }
}

// "id: xxx" / "password: yyy"（全角コロンにも対応）を解析する
function parseAuthFile(text) {
  const pick = (label) => {
    const m = text.match(new RegExp(`^\\s*${label}\\s*[：:]\\s*(\\S+)\\s*$`, 'mi'));
    return m ? m[1] : '';
  };
  return { user: pick('id'), password: pick('password') };
}

export function loadBasicAuth() {
  const envUser = process.env.FUSION_BASIC_USER;
  const envPassword = process.env.FUSION_BASIC_PASSWORD;
  if (envUser && envPassword) {
    return { user: envUser, password: envPassword, source: 'environment' };
  }

  const file = process.env.FUSION_BASIC_AUTH_FILE || DEFAULT_AUTH_FILE;
  if (!fs.existsSync(file)) {
    throw new Error(
      'Basic 認証情報が見つかりません。環境変数 FUSION_BASIC_USER / FUSION_BASIC_PASSWORD を設定するか、' +
        'FUSION_BASIC_AUTH_FILE で認証情報ファイルのパスを指定してください。'
    );
  }
  warnIfInsideRepository(file);
  const { user, password } = parseAuthFile(fs.readFileSync(file, 'utf8'));
  if (!user || !password) {
    throw new Error(`認証情報ファイルを解析できません: ${file}`);
  }
  return { user, password, source: 'file' };
}

export function loadConfig() {
  const host = (process.env.FUSION_HOST || '').replace(/\/+$/, '');
  if (!host) {
    throw new Error('FUSION_HOST を設定してください（例: https://<instance>.fa.oraclecloud.com）。');
  }
  const { user, password, source } = loadBasicAuth();
  const timeoutRaw = Number(process.env.FUSION_TIMEOUT_MS || 60000);
  return {
    host,
    baseUrl: host + BASE_PATH,
    crmBaseUrl: host + CRM_BASE_PATH,
    user,
    password,
    authSource: source,
    sourceSystem: process.env.FUSION_SOURCE_SYSTEM || SOURCE_SYSTEM,
    transactionType: process.env.FUSION_TRANSACTION_TYPE || TRANSACTION_TYPE,
    itemOrganizationId: process.env.FUSION_ITEM_ORGANIZATION_ID || '',
    timeoutMs: Number.isFinite(timeoutRaw) && timeoutRaw > 0 ? timeoutRaw : 60000,
  };
}
