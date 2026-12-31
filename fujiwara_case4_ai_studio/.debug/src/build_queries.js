const upstream = $context.$nodes.EXTRACT_NEEDS.$output || {};
const needs = upstream && upstream.result && typeof upstream.result === 'object' ? upstream.result : upstream;

const issues = [];
const trim = function (v) {
  return String(v == null ? '' : v).replace(/^\s+|\s+$/g, '');
};
const customerName = trim(needs.customerName);
const requiredDate = trim(needs.requiredDate);
const notes = trim(needs.notes);

const codeFromName = function (text) {
  const s = String(text || '');
  const m = s.match(/\b([A-Za-z]{1,8}[-\s]?\d+[A-Za-z0-9_-]*)\b/);
  if (m) {
    return m[1].toUpperCase().replace(/\s+/g, '');
  }
  const m2 = s.match(/\b([A-Za-z]{2,}[A-Za-z0-9]*_[A-Za-z0-9]+)\b/);
  return m2 ? m2[1].toUpperCase() : '';
};

const items = [];
const src = Array.isArray(needs.items) ? needs.items : [];
for (let i = 0; i < src.length; i += 1) {
  const it = src[i] || {};
  const qty = Number(it.quantity);
  let num = trim(it.itemNumber).toUpperCase().replace(/\s+/g, '');
  if (!num) {
    num = codeFromName(it.itemName);
  }
  if (!(qty > 0)) {
    continue;
  }
  if (!num) {
    issues.push('品目番号を特定できない明細があります: ' + trim(it.itemName));
    continue;
  }
  items.push({
    itemNumber: num,
    itemName: trim(it.itemName),
    quantity: qty
  });
}

if (customerName === '') {
  issues.push('顧客名が特定できません。顧客名（会社名）を教えてください。');
}
if (items.length === 0) {
  issues.push('品目番号付きの注文明細を特定できません。品目番号（例: FIT3205）と数量を教えてください。');
}

let prefix = '';
if (items.length > 0) {
  prefix = items[0].itemNumber;
  for (let i = 1; i < items.length; i += 1) {
    const other = items[i].itemNumber;
    let k = 0;
    const lim = Math.min(prefix.length, other.length);
    while (k < lim && prefix.charAt(k) === other.charAt(k)) {
      k += 1;
    }
    prefix = prefix.slice(0, k);
  }
  if (prefix.length < 2) {
    prefix = items[0].itemNumber;
  }
}

const escaped = prefix.replace(/'/g, "''");
const stockFilter = prefix ? "ItemNumber LIKE '" + escaped + "%'" : '';

const itemsQuery = stockFilter;
const aslQuery = prefix ? "Item LIKE '" + escaped + "%'" : "Status='Approved'";

return {
  ready: issues.length === 0,
  issues: issues,
  customerName: customerName,
  requiredDate: requiredDate,
  notes: notes,
  items: items,
  itemPrefix: prefix,
  itemsQuery: itemsQuery,
  stockFilter: stockFilter,
  aslQuery: aslQuery
};
