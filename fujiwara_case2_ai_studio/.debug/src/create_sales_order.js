const upstream = $context.$nodes.MATCH_PRODUCTS.$output || {};
const prep = upstream && upstream.result && typeof upstream.result === 'object' ? upstream.result : upstream;

const nowDigits = String($context.$system.$currentDateTime || '').replace(/[^0-9]/g, '');
const ymd = nowDigits.length >= 8 ? nowDigits.slice(0, 8) : '00000000';
const hhmm = nowDigits.length >= 12 ? nowDigits.slice(8, 12) : '0000';
const orderDate = ymd.slice(0, 4) + '-' + ymd.slice(4, 6) + '-' + ymd.slice(6, 8);
const orderNumber = 'SO-' + ymd + '-' + hhmm;

const sourceLines = Array.isArray(prep.lines) ? prep.lines : [];
const orderLines = [];
const shortageLines = [];
let subtotal = 0;
let totalQuantity = 0;

for (let i = 0; i < sourceLines.length; i += 1) {
  const line = sourceLines[i];
  const quantity = Number(line.quantity);
  const unitPrice = Number(line.unitPrice);
  const amount = Math.round(quantity * unitPrice);
  subtotal += amount;
  totalQuantity += quantity;
  orderLines.push({
    lineNumber: i + 1,
    productCode: line.productCode,
    productName: line.productName,
    unit: line.unit,
    quantity: quantity,
    unitPrice: unitPrice,
    amount: amount,
    availableForOrder: line.availableForOrder,
    shortage: line.shortage,
    requestedShipDate: prep.requiredDate || ''
  });
  if (Number(line.shortage) > 0) {
    shortageLines.push({
      productCode: line.productCode,
      productName: line.productName,
      unit: line.unit,
      supplierCode: line.supplierCode,
      supplierName: line.supplierName,
      orderedQuantity: quantity,
      availableForOrder: line.availableForOrder,
      onOrder: line.onOrder,
      shortage: Number(line.shortage),
      costPrice: Number(line.costPrice)
    });
  }
}

const taxAmount = Math.round(subtotal * 0.1);
const totalAmount = subtotal + taxAmount;

return {
  order: {
    orderNumber: orderNumber,
    status: '下書き',
    customerName: prep.customer ? prep.customer.name : '',
    customerCode: prep.customer ? prep.customer.code : '',
    isNewCustomer: prep.customer ? prep.customer.isNewCustomer : false,
    orderDate: orderDate,
    requiredDate: prep.requiredDate || '',
    currency: 'JPY',
    notes: prep.notes || '',
    createdBy: 'AIエージェント',
    lines: orderLines,
    lineCount: orderLines.length,
    totalQuantity: totalQuantity,
    subtotal: subtotal,
    taxAmount: taxAmount,
    totalAmount: totalAmount
  },
  hasShortage: shortageLines.length > 0,
  shortageCount: shortageLines.length,
  shortageLines: shortageLines
};
