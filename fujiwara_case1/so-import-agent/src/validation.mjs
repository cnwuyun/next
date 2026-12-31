// 要件定義書 3.1 の抽出結果検証。
// ネットワークには触れない純粋関数のみ。

const REQUIRED_HEADER = {
  sourceOrderNumber: '販売注文番号',
  customer: '得意先名',
  currency: '通貨',
};

function isNumber(value) {
  return typeof value === 'number' && Number.isFinite(value);
}

function toDate(value) {
  const m = String(value || '').match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (!m) return null;
  const d = new Date(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])));
  return Number.isNaN(d.getTime()) ? null : d;
}

export function validateOrder(order) {
  const issues = [];
  const warnings = [];
  const header = order?.header || {};
  const lines = Array.isArray(order?.lines) ? order.lines : [];

  for (const [key, label] of Object.entries(REQUIRED_HEADER)) {
    if (!String(header[key] || '').trim()) issues.push(`${label}が未取得です。`);
  }
  if (lines.length === 0) issues.push('明細が1行もありません。');

  const documentDate = toDate(header.documentDate);
  const shipDate = toDate(header.requestedShipDate);
  if (!documentDate) issues.push('帳票日が未取得、または日付形式が不正です（YYYY-MM-DD）。');
  if (!shipDate) issues.push('出荷予定日が未取得、または日付形式が不正です（YYYY-MM-DD）。');
  if (documentDate && shipDate && documentDate > shipDate) {
    issues.push('帳票日が出荷予定日より後になっています。');
  }

  let lineTotal = 0;
  lines.forEach((line, index) => {
    const label = `明細${line.lineNumber || index + 1}`;
    if (!String(line.productNumber || '').trim()) issues.push(`${label}: 品番が未取得です。`);
    if (!isNumber(line.quantity) || line.quantity <= 0) issues.push(`${label}: 数量が不正です。`);
    if (!isNumber(line.unitPrice) || line.unitPrice < 0) issues.push(`${label}: 単価が不正です。`);
    if (!isNumber(line.amount)) {
      issues.push(`${label}: 金額が未取得です。`);
    } else if (isNumber(line.quantity) && isNumber(line.unitPrice)) {
      const expected = Math.round(line.quantity * line.unitPrice);
      if (Math.abs(Math.round(line.amount) - expected) > 1) {
        issues.push(
          `${label}: 数量×単価(${expected.toLocaleString('ja-JP')})と金額(${line.amount.toLocaleString('ja-JP')})が一致しません。`
        );
      }
      lineTotal += Math.round(line.amount);
    }
    if (!toDate(line.requestedShipDate)) warnings.push(`${label}: 納期が未取得です。`);
  });

  if (isNumber(header.subtotal)) {
    if (Math.abs(header.subtotal - lineTotal) > 1) {
      issues.push(
        `明細合計(${lineTotal.toLocaleString('ja-JP')})と小計(${header.subtotal.toLocaleString('ja-JP')})が一致しません。`
      );
    }
  } else {
    issues.push('小計が未取得です。');
  }

  if (isNumber(header.subtotal) && isNumber(header.taxAmount) && isNumber(header.totalAmount)) {
    if (Math.abs(header.subtotal + header.taxAmount - header.totalAmount) > 1) {
      issues.push('小計＋税額が合計金額と一致しません。');
    }
  } else {
    issues.push('税額または合計金額が未取得です。');
  }

  return { ok: issues.length === 0, issues, warnings, lineTotal };
}

// 検証結果を日本語の表形式テキストにする
export function formatValidationTable(order, result) {
  const header = order.header || {};
  const money = (v) => (isNumber(v) ? v.toLocaleString('ja-JP') : '未取得');
  const rows = [
    ['販売注文番号', header.sourceOrderNumber || '未取得'],
    ['帳票日', header.documentDate || '未取得'],
    ['得意先', header.customer || '未取得'],
    ['出荷予定日', header.requestedShipDate || '未取得'],
    ['通貨', header.currency || '未取得'],
    ['明細件数', `${(order.lines || []).length} 行`],
    ['小計', money(header.subtotal)],
    ['消費税', money(header.taxAmount)],
    ['合計', money(header.totalAmount)],
  ];
  const width = Math.max(...rows.map(([k]) => k.length));
  const body = rows.map(([k, v]) => `  ${k.padEnd(width, '　')} : ${v}`).join('\n');

  const issues = result.issues.length
    ? `\n差異・欠落:\n${result.issues.map((s) => `  - ${s}`).join('\n')}`
    : '\n差異・欠落: なし';
  const warnings = result.warnings.length
    ? `\n警告:\n${result.warnings.map((s) => `  - ${s}`).join('\n')}`
    : '';

  return `【検証結果】${result.ok ? 'OK' : 'NG'}\n${body}${issues}${warnings}`;
}
