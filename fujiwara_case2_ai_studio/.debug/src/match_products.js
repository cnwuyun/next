const upstream = $context.$nodes.EXTRACT_NEEDS.$output || {};
const needs = upstream && upstream.result && typeof upstream.result === 'object' ? upstream.result : upstream;

const CATALOG = [
  { code: 'P-001', name: '車載マイコン 32bit MCU', category: '半導体', unit: '個', unitPrice: 1850, costPrice: 1320, supplierCode: 'S-001', supplierName: '東都セミコンダクター', safetyStock: 5000, onHand: 12000, reserved: 0, onOrder: 0 },
  { code: 'P-002', name: 'パワーMOSFET 100V', category: '半導体', unit: '個', unitPrice: 320, costPrice: 210, supplierCode: 'S-001', supplierName: '東都セミコンダクター', safetyStock: 20000, onHand: 45000, reserved: 0, onOrder: 0 },
  { code: 'P-003', name: 'CMOSイメージセンサー 8MP', category: '半導体', unit: '個', unitPrice: 4800, costPrice: 3500, supplierCode: 'S-001', supplierName: '東都セミコンダクター', safetyStock: 2000, onHand: 2500, reserved: 1800, onOrder: 0 },
  { code: 'P-004', name: '車載Ethernet PHY', category: '半導体', unit: '個', unitPrice: 2100, costPrice: 1500, supplierCode: 'S-001', supplierName: '東都セミコンダクター', safetyStock: 3000, onHand: 2100, reserved: 0, onOrder: 500 },
  { code: 'P-005', name: 'IGBTモジュール 650V', category: 'パワーデバイス', unit: '個', unitPrice: 18500, costPrice: 13800, supplierCode: 'S-005', supplierName: '欧州パワーセミコンダクターズ', safetyStock: 500, onHand: 1200, reserved: 0, onOrder: 0 },
  { code: 'P-006', name: '積層セラミックコンデンサ 100μF', category: '電子部品', unit: '個', unitPrice: 85, costPrice: 52, supplierCode: 'S-002', supplierName: '上海微電子部品', safetyStock: 50000, onHand: 45000, reserved: 30000, onOrder: 0 },
  { code: 'P-007', name: '高周波コネクタ', category: '電子部品', unit: '個', unitPrice: 420, costPrice: 260, supplierCode: 'S-002', supplierName: '上海微電子部品', safetyStock: 10000, onHand: 7800, reserved: 0, onOrder: 0 },
  { code: 'P-008', name: '車載リレー 12V', category: '電子部品', unit: '個', unitPrice: 680, costPrice: 450, supplierCode: 'S-004', supplierName: '関西電子部品工業', safetyStock: 8000, onHand: 9500, reserved: 0, onOrder: 3000 },
  { code: 'P-009', name: '水晶振動子 16MHz', category: '電子部品', unit: '個', unitPrice: 120, costPrice: 68, supplierCode: 'S-004', supplierName: '関西電子部品工業', safetyStock: 30000, onHand: 42000, reserved: 0, onOrder: 0 },
  { code: 'P-010', name: 'リチウムイオンキャパシタ', category: 'パワーデバイス', unit: '個', unitPrice: 3200, costPrice: 2250, supplierCode: 'S-005', supplierName: '欧州パワーセミコンダクターズ', safetyStock: 1500, onHand: 900, reserved: 0, onOrder: 0 },
  { code: 'P-011', name: '車載用DC-DCコンバータ', category: 'モジュール', unit: '個', unitPrice: 7800, costPrice: 5600, supplierCode: 'S-006', supplierName: '九州モジュール製作所', safetyStock: 800, onHand: 1450, reserved: 0, onOrder: 0 },
  { code: 'P-012', name: '産業用イメージセンサモジュール', category: 'モジュール', unit: '台', unitPrice: 45000, costPrice: 31000, supplierCode: 'S-006', supplierName: '九州モジュール製作所', safetyStock: 120, onHand: 260, reserved: 20, onOrder: 10 },
  { code: 'P-013', name: '組込みソフトウェア評価キット', category: '設計・開発', unit: 'セット', unitPrice: 88000, costPrice: 62000, supplierCode: 'S-006', supplierName: '九州モジュール製作所', safetyStock: 40, onHand: 18, reserved: 0, onOrder: 0 },
  { code: 'P-014', name: '半導体テスト用プローブカード', category: '設計・開発', unit: '枚', unitPrice: 220000, costPrice: 165000, supplierCode: 'S-004', supplierName: '関西電子部品工業', safetyStock: 25, onHand: 36, reserved: 6, onOrder: 0 },
  { code: 'P-015', name: '車載ミリ波レーダーモジュール', category: 'モジュール', unit: '台', unitPrice: 32000, costPrice: 23000, supplierCode: 'S-006', supplierName: '九州モジュール製作所', safetyStock: 300, onHand: 210, reserved: 60, onOrder: 0 },
  { code: 'P-016', name: '高信頼性プリント基板 6層', category: '設計・開発', unit: '枚', unitPrice: 5600, costPrice: 4100, supplierCode: 'S-004', supplierName: '関西電子部品工業', safetyStock: 1000, onHand: 1800, reserved: 100, onOrder: 0 },
  { code: 'P-017', name: 'パワーインダクタ 10μH', category: '電子部品', unit: '個', unitPrice: 260, costPrice: 170, supplierCode: 'S-002', supplierName: '上海微電子部品', safetyStock: 15000, onHand: 22000, reserved: 0, onOrder: 0 },
  { code: 'P-018', name: '車載コネクタハーネス', category: '電子部品', unit: '本', unitPrice: 1450, costPrice: 980, supplierCode: 'S-004', supplierName: '関西電子部品工業', safetyStock: 4000, onHand: 1600, reserved: 0, onOrder: 0 },
  { code: 'P-019', name: 'GaNパワー半導体', category: 'パワーデバイス', unit: '個', unitPrice: 6800, costPrice: 4900, supplierCode: 'S-005', supplierName: '欧州パワーセミコンダクターズ', safetyStock: 600, onHand: 780, reserved: 0, onOrder: 0 },
  { code: 'P-020', name: '組込みLinuxボード', category: '設計・開発', unit: '台', unitPrice: 38000, costPrice: 27000, supplierCode: 'S-006', supplierName: '九州モジュール製作所', safetyStock: 150, onHand: 95, reserved: 0, onOrder: 0 }
];

const CUSTOMERS = [
  { code: 'C-001', name: '東海オートモーティブ' },
  { code: 'C-002', name: '関西モビリティシステムズ' },
  { code: 'C-003', name: '九州カーエレクトロニクス' },
  { code: 'C-004', name: '北京新能源車載' },
  { code: 'C-005', name: 'シンガポール・スマートデバイス' },
  { code: 'C-006', name: 'ミュンヘン・オートエレクトロニクス' },
  { code: 'C-007', name: 'デトロイト・モビリティ・サプライ' },
  { code: 'C-008', name: 'ソウル・デジタルコンポーネンツ' },
  { code: 'C-009', name: '台北・エッジAIテック' },
  { code: 'C-010', name: 'バンガロール・エレクトロニクス' }
];

const issues = [];
const lines = [];

const customerName = String(needs.customerName || '').replace(/^\s+|\s+$/g, '');
const requiredDate = String(needs.requiredDate || '').replace(/^\s+|\s+$/g, '');
const notes = String(needs.notes || '').replace(/^\s+|\s+$/g, '');

let customerCode = '';
let isNewCustomer = true;
for (let c = 0; c < CUSTOMERS.length; c += 1) {
  if (CUSTOMERS[c].name === customerName) {
    customerCode = CUSTOMERS[c].code;
    isNewCustomer = false;
  }
}

const squeeze = function (value) {
  return String(value || '').replace(/\s+/g, '').toLowerCase();
};

const scoreOf = function (product, keyword) {
  const key = squeeze(keyword);
  if (key === '') {
    return 0;
  }
  const code = squeeze(product.code);
  const name = squeeze(product.name);
  const category = squeeze(product.category);
  if (key === code) {
    return 100;
  }
  if (key === name) {
    return 90;
  }
  if (name.indexOf(key) >= 0) {
    return 70 + key.length;
  }
  if (key.indexOf(name) >= 0) {
    return 60 + name.length;
  }
  if (category.indexOf(key) >= 0) {
    return 40 + key.length;
  }
  return 0;
};

const findCandidates = function (keyword) {
  const scored = [];
  for (let i = 0; i < CATALOG.length; i += 1) {
    const score = scoreOf(CATALOG[i], keyword);
    if (score > 0) {
      scored.push({ product: CATALOG[i], score: score });
    }
  }
  scored.sort(function (a, b) {
    return b.score - a.score;
  });
  return scored;
};

const stockStatusOf = function (available, safetyStock) {
  if (available < safetyStock) {
    return '不足';
  }
  if (available < safetyStock * 1.5) {
    return '注意';
  }
  return '十分';
};

if (customerName === '') {
  issues.push('顧客名が特定できません。顧客名（会社名）を教えてください。');
}

const requestedItems = Array.isArray(needs.items) ? needs.items : [];
if (requestedItems.length === 0) {
  issues.push('注文する商品と数量が特定できません。商品名と数量を教えてください。');
}

for (let i = 0; i < requestedItems.length; i += 1) {
  const item = requestedItems[i] || {};
  const keyword = String(item.itemName || '').replace(/^\s+|\s+$/g, '');
  const quantity = Number(item.quantity);
  const label = '明細' + (i + 1) + '「' + (keyword === '' ? '品名なし' : keyword) + '」';
  if (keyword === '') {
    issues.push(label + ': 商品名または商品コードがありません。');
    continue;
  }
  if (!isFinite(quantity) || quantity <= 0) {
    issues.push(label + ': 数量が正しくありません。');
    continue;
  }
  const candidates = findCandidates(keyword);
  if (candidates.length === 0) {
    issues.push(label + ': 商品マスタに該当する商品がありません。');
    continue;
  }
  if (candidates.length > 1 && candidates[0].score === candidates[1].score) {
    const names = [];
    for (let k = 0; k < candidates.length && k < 3; k += 1) {
      names.push(candidates[k].product.code + ' ' + candidates[k].product.name);
    }
    issues.push(label + ': 商品を1つに特定できません（候補: ' + names.join(' / ') + '）。商品コードで指定してください。');
    continue;
  }
  const product = candidates[0].product;
  const available = product.onHand - product.reserved;
  const shortage = Math.max(0, quantity - available - product.onOrder);
  lines.push({
    lineNumber: lines.length + 1,
    productCode: product.code,
    productName: product.name,
    category: product.category,
    unit: product.unit,
    quantity: quantity,
    unitPrice: product.unitPrice,
    amount: Math.round(quantity * product.unitPrice),
    costPrice: product.costPrice,
    supplierCode: product.supplierCode,
    supplierName: product.supplierName,
    safetyStock: product.safetyStock,
    onHand: product.onHand,
    reserved: product.reserved,
    onOrder: product.onOrder,
    availableForOrder: available,
    shortage: shortage,
    stockStatus: stockStatusOf(available, product.safetyStock)
  });
}

let totalQuantity = 0;
let estimatedAmount = 0;
for (let i = 0; i < lines.length; i += 1) {
  totalQuantity += lines[i].quantity;
  estimatedAmount += lines[i].amount;
}

return {
  ready: issues.length === 0 && lines.length > 0,
  issues: issues,
  customer: {
    name: customerName,
    code: customerCode,
    isNewCustomer: isNewCustomer,
    registeredInMaster: customerCode !== ''
  },
  requiredDate: requiredDate,
  notes: notes,
  lines: lines,
  summary: {
    lineCount: lines.length,
    totalQuantity: totalQuantity,
    estimatedAmount: estimatedAmount
  }
};
