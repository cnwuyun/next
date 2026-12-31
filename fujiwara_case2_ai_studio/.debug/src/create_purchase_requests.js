const upstream = $context.$nodes.CREATE_SALES_ORDER.$output || {};
const so = upstream && upstream.result && typeof upstream.result === 'object' ? upstream.result : upstream;
const order = so.order || {};
const shortageLines = Array.isArray(so.shortageLines) ? so.shortageLines : [];

const nowDigits = String($context.$system.$currentDateTime || '').replace(/[^0-9]/g, '');
const ymd = nowDigits.length >= 8 ? nowDigits.slice(0, 8) : '00000000';
const requestDate = ymd.slice(0, 4) + '-' + ymd.slice(4, 6) + '-' + ymd.slice(6, 8);

if (shortageLines.length === 0) {
  return {
    created: [],
    count: 0,
    totalAmount: 0,
    message: '在庫不足はありませんでした。購買申請は作成していません。'
  };
}

const groups = {};
const supplierCodes = [];

for (let i = 0; i < shortageLines.length; i += 1) {
  const line = shortageLines[i];
  const key = String(line.supplierCode || 'UNKNOWN');
  if (!groups[key]) {
    groups[key] = {
      supplierCode: key,
      supplierName: line.supplierName,
      items: [],
      totalAmount: 0
    };
    supplierCodes.push(key);
  }
  const quantity = Number(line.shortage);
  const unitPrice = Number(line.costPrice);
  const amount = Math.round(quantity * unitPrice);
  groups[key].items.push({
    productCode: line.productCode,
    productName: line.productName,
    unit: line.unit,
    quantity: quantity,
    unitPrice: unitPrice,
    amount: amount,
    reason: '在庫不足分（注文 ' + line.orderedQuantity + ' / 引当可能在庫 ' + line.availableForOrder + ' / 発注残 ' + line.onOrder + '）'
  });
  groups[key].totalAmount += amount;
}

supplierCodes.sort();

const created = [];
let grandTotal = 0;
for (let i = 0; i < supplierCodes.length; i += 1) {
  const group = groups[supplierCodes[i]];
  grandTotal += group.totalAmount;
  created.push({
    requestNumber: 'PR-' + ymd + '-' + String(group.supplierCode).replace('-', ''),
    status: '下書き',
    requestDate: requestDate,
    supplierCode: group.supplierCode,
    supplierName: group.supplierName,
    currency: 'JPY',
    salesOrderNumber: order.orderNumber || '',
    notes: '販売注文 ' + (order.orderNumber || '') + ' の在庫不足分を補充',
    items: group.items,
    itemCount: group.items.length,
    totalAmount: group.totalAmount
  });
}

return {
  created: created,
  count: created.length,
  totalAmount: grandTotal,
  message: created.length + '件の購買申請ドラフトを仕入先ごとに作成しました。'
};
