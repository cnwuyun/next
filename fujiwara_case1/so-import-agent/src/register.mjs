// 登録オーケストレーション: 検証 → 重複チェック → 承認ゲート → ヘッダー → 明細 → 読み戻し → レポート
import { validateOrder } from './validation.mjs';
import { summarizeResponse } from './fusion-client.mjs';

const money = (v) =>
  typeof v === 'number' && Number.isFinite(v) ? v.toLocaleString('ja-JP') : '未取得';

export function buildHeaderPayload(order, options = {}) {
  const h = order.header;
  const payload = {
    // Order Hub は SourceTransactionId（外部システム側の取引ID）が必須
    SourceTransactionId: h.sourceOrderNumber,
    SourceTransactionNumber: h.sourceOrderNumber,
    SourceTransactionSystem: options.sourceSystem || 'LEG1',
    BuyingPartyName: h.customer,
    RequestedShipDate: h.requestedShipDate,
    // 通貨は帳票記載値
    TransactionalCurrencyCode: h.currency,
  };
  // 取引タイプは Fusion 側マスタ値（帳票の項目ではない）。空指定なら送らない
  const transactionType = h.transactionType !== undefined ? h.transactionType : options.transactionType;
  if (transactionType) payload.TransactionTypeCode = transactionType;

  // 事業単位・得意先IDは環境側マスタの値（帳票からは決まらない）
  if (h.businessUnitId) {
    payload.BusinessUnitId = Number(h.businessUnitId);
    payload.RequestingBusinessUnitId = Number(h.businessUnitId);
  }
  if (h.buyingPartyId) payload.BuyingPartyId = Number(h.buyingPartyId);
  // 価格戦略は事業単位ごとのマスタ値。未指定だと外部システム受注は価格付けに失敗する
  if (h.pricingStrategyId) payload.PricingStrategyId = Number(h.pricingStrategyId);
  if (h.pricingSegmentCode) payload.PricingSegmentCode = h.pricingSegmentCode;
  if (h.freezePriceFlag !== undefined) payload.FreezePriceFlag = Boolean(h.freezePriceFlag);
  // 出荷先・請求先は子リソースで指定する
  if (h.shipToAddressId) {
    payload.shipToCustomer = [
      { PartyId: Number(h.buyingPartyId), AddressId: Number(h.shipToAddressId) },
    ];
  } else if (h.shipToSiteId) {
    // 住所IDを取得できない場合は得意先サイトIDで指定する
    payload.shipToCustomer = [
      { PartyId: Number(h.buyingPartyId), SiteId: Number(h.shipToSiteId) },
    ];
  }
  if (h.billToSiteUseId) {
    // bill-to はサイト利用（SiteUse）で指定する。住所IDは Fusion 側で採番される
    payload.billToCustomer = [
      {
        ...(h.billToCustomerAccountId
          ? { CustomerAccountId: Number(h.billToCustomerAccountId) }
          : {}),
        SiteUseId: Number(h.billToSiteUseId),
      },
    ];
  } else if (h.billToAddressId) {
    payload.billToCustomer = [
      { AddressId: Number(h.billToAddressId), CustomerAccountId: Number(h.buyingPartyId) },
    ];
  }
  return payload;
}

export function buildLinePayload(line, order) {
  const lineNumber = String(line.lineNumber);
  const payload = {
    // Order Hub は明細の外部ID・スケジュール番号が必須
    SourceTransactionLineId: lineNumber,
    SourceTransactionLineNumber: lineNumber,
    SourceTransactionScheduleId: '1',
    SourceScheduleNumber: '1',
    ProductNumber: line.productNumber,
    OrderedQuantity: line.quantity,
    // 帳票の単位（個）に対応する Fusion の単位コード
    OrderedUOMCode: line.uomCode || 'Ea',
    // 参考受注と同じく定価・売価を保持し、明細種別を明示する
    UnitListPrice: line.unitPrice,
    UnitSellingPrice: line.unitPrice,
    TransactionLineTypeCode: line.lineTypeCode || 'ORA_BUY',
    TransactionCategoryCode: line.categoryCode || 'ORDER',
    RequestedShipDate: line.requestedShipDate || order.header.requestedShipDate,
  };
  // 明細にも請求先の子リソースが必要（ヘッダー側の設定だけでは不足する場合がある）
  const h = order.header;
  if (h.billToSiteUseId) {
    payload.billToCustomer = [
      {
        ...(h.billToCustomerAccountId
          ? { CustomerAccountId: Number(h.billToCustomerAccountId) }
          : {}),
        SiteUseId: Number(h.billToSiteUseId),
      },
    ];
  } else if (h.billToAddressId) {
    payload.billToCustomer = [{ AddressId: Number(h.billToAddressId) }];
  }
  if (h.shipToAddressId) {
    payload.shipToCustomer = [{ AddressId: Number(h.shipToAddressId) }];
  }
  return payload;
}

function pickExistingOrder(item) {
  return {
    OrderKey: item.OrderKey,
    SourceTransactionNumber: item.SourceTransactionNumber,
    StatusCode: item.StatusCode,
    OrderedTotal: item.OrderedTotal,
    TransactionalCurrencyCode: item.TransactionalCurrencyCode,
  };
}

export async function registerSalesOrder(order, client, options = {}) {
  const { approve = false, sourceSystem = 'LEG1', transactionType = 'ORDER', appendLines = false } = options;

  const validation = validateOrder(order);
  if (!validation.ok) return { status: 'invalid', validation };

  // 1) 重複チェック（帳票番号を SourceTransactionNumber として照会）
  const dup = await client.findOrderBySourceNumber(order.header.sourceOrderNumber);
  if (dup.status !== 200) {
    return {
      status: 'error',
      stage: '重複チェック',
      httpStatus: dup.status,
      detail: summarizeResponse(dup),
    };
  }
  const existing = (dup.json?.items || []).map(pickExistingOrder);
  // --append-lines: 同一番号の受注が 1 件だけ存在する場合、その受注へ明細のみ追記する
  const appendTarget = appendLines && existing.length === 1 ? existing[0].OrderKey : null;
  if (existing.length > 0 && !appendTarget) return { status: 'duplicate', validation, existing };

  const headerPayload = buildHeaderPayload(order, { sourceSystem, transactionType });
  const linePayloads = order.lines.map((line) => buildLinePayload(line, order));

  // 2) 承認前はプレビューのみ（書き込みなし）
  if (!approve) return { status: 'preview', validation, headerPayload, linePayloads, appendTarget };

  // 3) ヘッダー起票（Order Hub は明細1行以上の同時指定が必要）
  let orderKey = appendTarget;
  let headerHttpStatus = null;
  let linesCreatedWithHeader = false;
  if (!orderKey) {
    const requestNested = () => ({ ...headerPayload, lines: linePayloads });
    let headerRes = await client.createHeader(requestNested());
    if (!headerRes.ok && /TransactionType/i.test(summarizeResponse(headerRes))) {
      // 取引タイプ未設定環境向けのフォールバック（1 回のみ）
      delete headerPayload.TransactionTypeCode;
      headerRes = await client.createHeader(requestNested());
    }
    linesCreatedWithHeader = headerRes.ok; // 明細込みで起票できた場合は個別起票しない

    // 価格付けエラーの場合は明細なしヘッダーを作らず、そのまま失敗として返す
    if (!headerRes.ok && /FOM-\d+|can't price|cannot identify a charge/i.test(summarizeResponse(headerRes))) {
      return {
        status: 'error',
        stage: '明細起票（価格付け）',
        httpStatus: headerRes.status,
        detail: summarizeResponse(headerRes),
        headerPayload,
      };
    }

    if (!headerRes.ok) {
      // 明細の同時指定が受け付けられない場合はヘッダー単独で再試行する
      headerRes = await client.createHeader(headerPayload);
      linesCreatedWithHeader = false;
    }
    if (!headerRes.ok) {
      return {
        status: 'error',
        stage: 'ヘッダー起票',
        httpStatus: headerRes.status,
        detail: summarizeResponse(headerRes),
        headerPayload,
      };
    }
    orderKey = headerRes.json?.OrderKey;
    headerHttpStatus = headerRes.status;
    if (!orderKey) {
      return { status: 'error', stage: 'ヘッダー起票', detail: 'OrderKey が返却されませんでした。' };
    }
  }

  // 4) 明細起票（ヘッダーと同時に送れなかった場合のみ、帳票の行順に 1 行ずつ）
  const failures = [];
  let succeeded = linesCreatedWithHeader ? linePayloads.length : 0;
  if (!linesCreatedWithHeader) {
    for (let i = 0; i < linePayloads.length; i += 1) {
      const payload = linePayloads[i];
      const res = await client.createLine(orderKey, payload);
      if (res.ok) {
        succeeded += 1;
      } else {
        failures.push({
          lineNumber: order.lines[i].lineNumber ?? i + 1,
          productNumber: payload.ProductNumber,
          httpStatus: res.status,
          detail: summarizeResponse(res, 400),
        });
      }
    }
  }

  // 5) 読み戻し
  const readback = await readbackSalesOrder(client, orderKey);

  return {
    status: failures.length === 0 ? 'registered' : 'registered-partial',
    validation,
    orderKey,
    header: { httpStatus: headerHttpStatus, OrderKey: orderKey },
    lines: { attempted: linePayloads.length, succeeded, failures },
    readback,
  };
}

export async function readbackSalesOrder(client, orderKey) {
  const res = await client.getOrder(orderKey);
  if (!res.ok) {
    return { ok: false, httpStatus: res.status, detail: summarizeResponse(res) };
  }
  const order = res.json?.items?.[0] || res.json || {};
  // 明細はヘッダ応答に含まれないため child リソースから取得する
  const linesRes = await client.getLines(orderKey);
  const items = linesRes.ok ? linesRes.json?.items || [] : [];
  return {
    ok: true,
    OrderKey: order.OrderKey,
    StatusCode: order.StatusCode,
    SubmissionStatus: order.SubmissionStatus,
    OrderedTotal: order.OrderedTotal,
    TransactionalCurrencyCode: order.TransactionalCurrencyCode,
    lineCount: items.length,
    lines: items.map((l) => ({
      lineNumber: l.SourceTransactionLineNumber,
      productNumber: l.ProductNumber,
      uomCode: l.OrderedUOMCode,
      quantity: l.OrderedQuantity,
      unitPrice: l.UnitSellingPrice,
      amount: l.ExtendedAmount,
      priceList: l.AppliedPriceListName,
      status: l.StatusCode,
    })),
  };
}

// 日本語レポート
export function buildReport(result, order) {
  const header = order?.header || {};
  const head = `=== 販売注文登録レポート ===`;
  const base = [
    `帳票番号: ${header.sourceOrderNumber || '未取得'}`,
    `得意先: ${header.customer || '未取得'}`,
    `帳票日: ${header.documentDate || '未取得'} / 出荷予定日: ${header.requestedShipDate || '未取得'}`,
    `通貨: ${header.currency || '未取得'}`,
    `金額: 小計 ${money(header.subtotal)} / 税 ${money(header.taxAmount)} / 合計 ${money(header.totalAmount)}`,
  ];

  if (result.status === 'invalid') {
    return [
      head,
      ...base,
      '結果: 検証エラーのため登録していません。',
      ...result.validation.issues.map((s) => `  - ${s}`),
      ...result.validation.warnings.map((s) => `  - (警告) ${s}`),
    ].join('\n');
  }

  if (result.status === 'duplicate') {
    const list = result.existing
      .map((o) => `  - 受注キー ${o.OrderKey} / ステータス ${o.StatusCode ?? '未知'} / 合計 ${o.OrderedTotal ?? '未知'}`)
      .join('\n');
    return [
      head,
      ...base,
      '結果: 同一帳票番号が既に登録されているため、登録していません。',
      list,
    ].join('\n');
  }

  if (result.status === 'preview') {
    const lines = result.linePayloads
      .map(
        (p, i) =>
          `  ${String(i + 1).padStart(2, ' ')}. ${p.ProductNumber} / 数量 ${money(p.OrderedQuantity)} / 単価 ${money(p.UnitSellingPrice)} / 納期 ${p.RequestedShipDate}`
      )
      .join('\n');
    return [
      head,
      ...base,
      '結果: 登録前プレビュー（まだ書き込みしていません）。承認後に再実行してください。',
      ...(result.appendTarget ? [`追記先の既存受注: ${result.appendTarget}`] : []),
      `ヘッダー送信内容: ${JSON.stringify(result.headerPayload)}`,
      `明細送信内容 (${result.linePayloads.length} 行):`,
      lines,
    ].join('\n');
  }

  if (result.status === 'error') {
    const hint = /Too many objects match|cannot be set/.test(result.detail || '')
      ? '\nヒント: 請求先（bill-to）の SiteUseId を --bill-to-site-use-id で指定してください（AddressId では一意に解決できません）。'
      : '';
    return [
      head,
      ...base,
      `結果: ${result.stage}で失敗しました（HTTP ${result.httpStatus ?? '不明'}）。`,
      `詳細: ${result.detail || '不明'}${hint}`,
    ].join('\n');
  }

  // registered / registered-partial
  const rb = result.readback || {};
  const warn = [...(result.validation.warnings || [])];
  if (result.status === 'registered-partial') {
    warn.push(`${result.lines.failures.length} 行の明細登録に失敗しました。`);
    result.lines.failures.forEach((f) => {
      warn.push(`明細${f.lineNumber} (${f.productNumber}): HTTP ${f.httpStatus} ${f.detail}`);
    });
  }
  if (rb.ok && rb.lineCount !== result.lines.attempted) {
    warn.push(`読み戻しの明細件数(${rb.lineCount})が起票件数(${result.lines.attempted})と一致しません。`);
  }

  return [
    head,
    ...base,
    `受注キー: ${result.orderKey}`,
    `ステータス: ${rb.StatusCode ?? '未取得'}${rb.SubmissionStatus ? ` / ${rb.SubmissionStatus}` : ''}`,
    `明細: 抽出 ${order.lines.length} 行 / 起票成功 ${result.lines.succeeded} 行 / 読み戻し ${rb.ok ? rb.lineCount : '未取得'} 行`,
    `登録後の合計: ${money(rb.OrderedTotal)} ${rb.TransactionalCurrencyCode || ''}`.trim(),
    warn.length ? `警告・未解決事項:\n${warn.map((s) => `  - ${s}`).join('\n')}` : '警告・未解決事項: なし',
  ].join('\n');
}
