const result = (function(){
const THRESHOLD = 3000000;
const CURRENCY = "JPY";
const TARGET_MONTH = "2027-01";
const AS_OF = "2027-01-15";

const customers = [
  { code: "C-001", name: "東都モビリティ株式会社", industry: "自動車", contact: "購買部 佐伯様", creditLimit: 120000000 },
  { code: "C-002", name: "ミナト電機株式会社", industry: "産業機器", contact: "調達部 三浦様", creditLimit: 90000000 },
  { code: "C-003", name: "北斗テクノロジーズ株式会社", industry: "計測機器", contact: "購買部 高梨様", creditLimit: 60000000 },
  { code: "C-004", name: "セイワ電子工業株式会社", industry: "電子部品", contact: "資材部 早瀬様", creditLimit: 75000000 },
  { code: "C-005", name: "フロンティアロボティクス株式会社", industry: "ロボティクス", contact: "調達部 一ノ瀬様", creditLimit: 80000000 },
  { code: "C-006", name: "光和ソリューションズ株式会社", industry: "エネルギー", contact: "購買部 大庭様", creditLimit: 50000000 },
  { code: "C-007", name: "ネオステラデバイス株式会社", industry: "医療機器", contact: "資材部 神谷様", creditLimit: 55000000 },
  { code: "C-008", name: "アオバインダストリー株式会社", industry: "産業機械", contact: "購買部 有馬様", creditLimit: 40000000 }
];

const suppliers = [
  { code: "S-001", name: "アジアンセミコンダクター", country: "台湾", leadTimeDays: 45, paymentTerms: "翌月末" },
  { code: "S-002", name: "サクラ電子部品株式会社", country: "日本", leadTimeDays: 30, paymentTerms: "翌々月末" },
  { code: "S-003", name: "グローバルウェハ", country: "シンガポール", leadTimeDays: 60, paymentTerms: "前払20%" },
  { code: "S-004", name: "パシフィックメモリ", country: "韓国", leadTimeDays: 40, paymentTerms: "翌月末" },
  { code: "S-005", name: "ユーロシリコン", country: "ドイツ", leadTimeDays: 75, paymentTerms: "翌々月末" }
];

const products = [
  { code: "P-001", name: "32bit マイコン", category: "半導体", unit: "個", unitPrice: 1850, unitCost: 1320, supplierCode: "S-001", safetyStock: 5000, lotSize: 500, moq: 500 },
  { code: "P-002", name: "IGBT パワーモジュール 650V", category: "パワーデバイス", unit: "個", unitPrice: 18500, unitCost: 13800, supplierCode: "S-005", safetyStock: 500, lotSize: 50, moq: 50 },
  { code: "P-003", name: "車載 SoC (ADAS)", category: "半導体", unit: "個", unitPrice: 42000, unitCost: 31000, supplierCode: "S-003", safetyStock: 200, lotSize: 100, moq: 100 },
  { code: "P-004", name: "MOSFET 100V", category: "パワーデバイス", unit: "個", unitPrice: 320, unitCost: 210, supplierCode: "S-001", safetyStock: 20000, lotSize: 1000, moq: 1000 },
  { code: "P-005", name: "電源 IC", category: "半導体", unit: "個", unitPrice: 780, unitCost: 540, supplierCode: "S-002", safetyStock: 8000, lotSize: 1000, moq: 1000 },
  { code: "P-006", name: "DDR4 メモリ 8Gb", category: "メモリ", unit: "個", unitPrice: 4800, unitCost: 3900, supplierCode: "S-004", safetyStock: 2000, lotSize: 200, moq: 200 },
  { code: "P-007", name: "温度センサ IC", category: "半導体", unit: "個", unitPrice: 260, unitCost: 160, supplierCode: "S-002", safetyStock: 10000, lotSize: 1000, moq: 1000 },
  { code: "P-008", name: "基板対基板コネクタ", category: "電子部品", unit: "個", unitPrice: 420, unitCost: 260, supplierCode: "S-004", safetyStock: 8000, lotSize: 1000, moq: 1000 },
  { code: "P-009", name: "イメージセンサ 8MP", category: "半導体", unit: "個", unitPrice: 4800, unitCost: 3500, supplierCode: "S-003", safetyStock: 1000, lotSize: 100, moq: 100 },
  { code: "P-010", name: "8bit マイコン", category: "半導体", unit: "個", unitPrice: 340, unitCost: 220, supplierCode: "S-001", safetyStock: 12000, lotSize: 1000, moq: 1000 },
  { code: "P-011", name: "車載 DC-DC コンバータ", category: "電子部品", unit: "個", unitPrice: 1250, unitCost: 980, supplierCode: "S-002", safetyStock: 6000, lotSize: 500, moq: 500 },
  { code: "P-012", name: "組込みソフトウェアライセンス", category: "ソフトウェア", unit: "式", unitPrice: 25000, unitCost: 18000, supplierCode: "S-005", safetyStock: 0, lotSize: 1, moq: 1 }
];

const inventory = [
  { productCode: "P-001", warehouse: "本社倉庫", quantity: 6200, reserved: 1200 },
  { productCode: "P-002", warehouse: "本社倉庫", quantity: 900, reserved: 100 },
  { productCode: "P-003", warehouse: "本社倉庫", quantity: 220, reserved: 40 },
  { productCode: "P-004", warehouse: "埼玉物流センター", quantity: 45000, reserved: 5000 },
  { productCode: "P-005", warehouse: "埼玉物流センター", quantity: 12000, reserved: 1000 },
  { productCode: "P-006", warehouse: "本社倉庫", quantity: 3500, reserved: 300 },
  { productCode: "P-007", warehouse: "埼玉物流センター", quantity: 18000, reserved: 2000 },
  { productCode: "P-008", warehouse: "埼玉物流センター", quantity: 16000, reserved: 2000 },
  { productCode: "P-009", warehouse: "本社倉庫", quantity: 1500, reserved: 100 },
  { productCode: "P-010", warehouse: "埼玉物流センター", quantity: 26000, reserved: 3000 },
  { productCode: "P-011", warehouse: "本社倉庫", quantity: 10000, reserved: 1500 },
  { productCode: "P-012", warehouse: "-（ライセンス）", quantity: 0, reserved: 0 }
];

const plans = [
  { planId: 101, month: "2027-01", customerCode: "C-001", productCode: "P-001", planQty: 1000, previousQty: 1000, updatedBy: "manual", note: "" },
  { planId: 102, month: "2027-01", customerCode: "C-002", productCode: "P-001", planQty: 4500, previousQty: 2000, updatedBy: "agent", note: "内示第2版を反映" },
  { planId: 103, month: "2027-01", customerCode: "C-001", productCode: "P-002", planQty: 280, previousQty: 300, updatedBy: "agent", note: "内示第2版（減）を反映" },
  { planId: 104, month: "2027-01", customerCode: "C-005", productCode: "P-003", planQty: 260, previousQty: 120, updatedBy: "agent", note: "内示増を反映" },
  { planId: 105, month: "2027-01", customerCode: "C-003", productCode: "P-004", planQty: 20000, previousQty: 20000, updatedBy: "manual", note: "" },
  { planId: 106, month: "2027-01", customerCode: "C-006", productCode: "P-005", planQty: 6000, previousQty: 6000, updatedBy: "manual", note: "" },
  { planId: 107, month: "2027-01", customerCode: "C-007", productCode: "P-006", planQty: 2400, previousQty: 2400, updatedBy: "manual", note: "" },
  { planId: 108, month: "2027-01", customerCode: "C-003", productCode: "P-007", planQty: 10000, previousQty: 10000, updatedBy: "manual", note: "" },
  { planId: 109, month: "2027-01", customerCode: "C-004", productCode: "P-008", planQty: 10000, previousQty: 8000, updatedBy: "agent", note: "内示増を反映" },
  { planId: 110, month: "2027-01", customerCode: "C-007", productCode: "P-009", planQty: 1000, previousQty: 1000, updatedBy: "manual", note: "" },
  { planId: 111, month: "2027-01", customerCode: "C-005", productCode: "P-011", planQty: 6000, previousQty: 6000, updatedBy: "manual", note: "" }
];

const forecasts = [
  { customerCode: "C-002", productCode: "P-001", targetMonth: "2027-01", revision: 1, quantity: 2000, receivedDate: "2026-12-05", note: "月初内示" },
  { customerCode: "C-002", productCode: "P-001", targetMonth: "2027-01", revision: 2, quantity: 4500, receivedDate: "2027-01-13", note: "量産立ち上がりで需要見直し" },
  { customerCode: "C-005", productCode: "P-003", targetMonth: "2027-01", revision: 1, quantity: 120, receivedDate: "2026-12-08", note: "月初内示" },
  { customerCode: "C-005", productCode: "P-003", targetMonth: "2027-01", revision: 2, quantity: 260, receivedDate: "2027-01-14", note: "新規車種の立上げ前倒し" },
  { customerCode: "C-004", productCode: "P-008", targetMonth: "2027-01", revision: 1, quantity: 8000, receivedDate: "2026-12-10", note: "月初内示" },
  { customerCode: "C-004", productCode: "P-008", targetMonth: "2027-01", revision: 2, quantity: 12000, receivedDate: "2027-01-12", note: "量産機種の追加受注見込み" },
  { customerCode: "C-001", productCode: "P-002", targetMonth: "2027-01", revision: 1, quantity: 300, receivedDate: "2026-12-06", note: "月初内示" },
  { customerCode: "C-001", productCode: "P-002", targetMonth: "2027-01", revision: 2, quantity: 280, receivedDate: "2027-01-11", note: "生産調整により微減" },
  { customerCode: "C-001", productCode: "P-001", targetMonth: "2027-01", revision: 1, quantity: 1000, receivedDate: "2026-12-07", note: "月初内示" },
  { customerCode: "C-003", productCode: "P-004", targetMonth: "2027-01", revision: 1, quantity: 20000, receivedDate: "2026-12-09", note: "月初内示" },
  { customerCode: "C-006", productCode: "P-005", targetMonth: "2027-01", revision: 1, quantity: 6000, receivedDate: "2026-12-11", note: "月初内示" },
  { customerCode: "C-007", productCode: "P-006", targetMonth: "2027-01", revision: 1, quantity: 2400, receivedDate: "2026-12-12", note: "月初内示" },
  { customerCode: "C-003", productCode: "P-007", targetMonth: "2027-01", revision: 1, quantity: 10000, receivedDate: "2026-12-12", note: "月初内示" },
  { customerCode: "C-007", productCode: "P-009", targetMonth: "2027-01", revision: 1, quantity: 1000, receivedDate: "2026-12-13", note: "月初内示" },
  { customerCode: "C-005", productCode: "P-011", targetMonth: "2027-01", revision: 1, quantity: 6000, receivedDate: "2026-12-13", note: "月初内示" }
];

const orders = [
  { orderNo: "SO-26001", orderDate: "2026-12-18", customerCode: "C-002", productCode: "P-001", quantity: 1500, unitPrice: 1850, deliveryDate: "2027-01-20", status: "受注" },
  { orderNo: "SO-26002", orderDate: "2026-12-19", customerCode: "C-001", productCode: "P-001", quantity: 800, unitPrice: 1850, deliveryDate: "2027-01-28", status: "出荷待ち" },
  { orderNo: "SO-26003", orderDate: "2026-12-20", customerCode: "C-005", productCode: "P-003", quantity: 120, unitPrice: 42000, deliveryDate: "2027-01-25", status: "受注" },
  { orderNo: "SO-26004", orderDate: "2026-12-21", customerCode: "C-004", productCode: "P-008", quantity: 4000, unitPrice: 420, deliveryDate: "2027-01-18", status: "受注" },
  { orderNo: "SO-26005", orderDate: "2026-12-22", customerCode: "C-006", productCode: "P-008", quantity: 3000, unitPrice: 420, deliveryDate: "2027-01-22", status: "出荷待ち" },
  { orderNo: "SO-26006", orderDate: "2026-12-22", customerCode: "C-001", productCode: "P-002", quantity: 200, unitPrice: 18500, deliveryDate: "2027-01-30", status: "受注" },
  { orderNo: "SO-26007", orderDate: "2026-12-24", customerCode: "C-003", productCode: "P-004", quantity: 8000, unitPrice: 320, deliveryDate: "2027-01-15", status: "受注" },
  { orderNo: "SO-26008", orderDate: "2026-12-25", customerCode: "C-007", productCode: "P-006", quantity: 1200, unitPrice: 4800, deliveryDate: "2027-01-27", status: "出荷待ち" },
  { orderNo: "SO-26009", orderDate: "2026-12-26", customerCode: "C-006", productCode: "P-005", quantity: 3000, unitPrice: 780, deliveryDate: "2027-01-19", status: "受注" },
  { orderNo: "SO-26010", orderDate: "2026-12-27", customerCode: "C-007", productCode: "P-009", quantity: 400, unitPrice: 4800, deliveryDate: "2027-01-23", status: "受注" },
  { orderNo: "SO-26011", orderDate: "2026-12-28", customerCode: "C-003", productCode: "P-007", quantity: 4000, unitPrice: 260, deliveryDate: "2027-01-21", status: "出荷待ち" },
  { orderNo: "SO-26012", orderDate: "2026-12-28", customerCode: "C-005", productCode: "P-011", quantity: 2500, unitPrice: 1250, deliveryDate: "2027-01-26", status: "受注" },
  { orderNo: "SO-26013", orderDate: "2026-12-15", customerCode: "C-004", productCode: "P-008", quantity: 2000, unitPrice: 420, deliveryDate: "2027-01-10", status: "出荷済" },
  { orderNo: "SO-26014", orderDate: "2026-12-16", customerCode: "C-002", productCode: "P-001", quantity: 600, unitPrice: 1850, deliveryDate: "2027-01-08", status: "出荷済" }
];

const purchaseRequests = [
  { requestNo: "PR-2027-0011", requestDate: "2026-12-20", productCode: "P-001", supplierCode: "S-001", quantity: 2000, unitPrice: 1320, amount: 2640000, requiredDate: "2027-01-31", status: "承認済", approvalRequired: false, source: "manual", reason: "定常補充", decidedAt: "2026-12-22" },
  { requestNo: "PR-2027-0012", requestDate: "2027-01-06", productCode: "P-003", supplierCode: "S-003", quantity: 300, unitPrice: 31000, amount: 9300000, requiredDate: "2027-02-20", status: "承認待ち", approvalRequired: true, source: "agent", reason: "車載 SoC の内示増対応", decidedAt: null },
  { requestNo: "PR-2027-0013", requestDate: "2027-01-05", productCode: "P-011", supplierCode: "S-002", quantity: 400, unitPrice: 980, amount: 392000, requiredDate: "2027-01-25", status: "発注済", approvalRequired: false, source: "manual", reason: "安全在庫割れ対応", decidedAt: "2027-01-05" },
  { requestNo: "PR-2027-0014", requestDate: "2027-01-07", productCode: "P-006", supplierCode: "S-004", quantity: 1000, unitPrice: 3900, amount: 3900000, requiredDate: "2027-01-29", status: "承認済", approvalRequired: true, source: "agent", reason: "メモリ需給逼迫への先行手当", decidedAt: "2027-01-09" },
  { requestNo: "PR-2027-0015", requestDate: "2027-01-08", productCode: "P-002", supplierCode: "S-005", quantity: 200, unitPrice: 13800, amount: 2760000, requiredDate: "2027-03-10", status: "却下", approvalRequired: false, source: "manual", reason: "単価交渉不調のため却下", decidedAt: "2027-01-10" },
  { requestNo: "PR-2027-0016", requestDate: "2027-01-12", productCode: "P-008", supplierCode: "S-004", quantity: 5000, unitPrice: 260, amount: 1300000, requiredDate: "2027-02-15", status: "申請中", approvalRequired: false, source: "manual", reason: "コネクタ増産分の補充", decidedAt: null },
  { requestNo: "PR-2027-0018", requestDate: "2027-01-13", productCode: "P-009", supplierCode: "S-003", quantity: 1000, unitPrice: 3500, amount: 3500000, requiredDate: "2027-02-28", status: "承認待ち", approvalRequired: true, source: "agent", reason: "イメージセンサ内示増対応", decidedAt: null }
];

const supplierResponses = [
  { responseId: "SR-2027-001", requestNo: "PR-2027-0012", productCode: "P-003", productName: "車載 SoC (ADAS)", supplierCode: "S-003", supplierName: "グローバルウェハ", status: "回答済み", answer: "増産は一部可能（200個まで）。300個は2027-02-20、残りは2027-03-10。", requestedQty: 300, acceptedQty: 200, promisedDate: "2027-02-20", respondedDate: "2027-01-14" },
  { responseId: "SR-2027-002", requestNo: null, productCode: "P-001", productName: "32bit マイコン", supplierCode: "S-001", supplierName: "アジアンセミコンダクター", status: "回答待ち", answer: "増産可否を確認中（回答期限 2027-01-16）", requestedQty: 3000, acceptedQty: 0, promisedDate: "", respondedDate: "2027-01-13" },
  { responseId: "SR-2027-003", requestNo: "PR-2027-0016", productCode: "P-008", productName: "基板対基板コネクタ", supplierCode: "S-004", supplierName: "パシフィックメモリ", status: "回答済み", answer: "全量対応可。2027-01-29 納入可能。", requestedQty: 5000, acceptedQty: 5000, promisedDate: "2027-01-29", respondedDate: "2027-01-12" }
];

const productByCode = {};
products.forEach(function (p) { productByCode[p.code] = p; });
const customerByCode = {};
customers.forEach(function (c) { customerByCode[c.code] = c; });
const supplierByCode = {};
suppliers.forEach(function (s) { supplierByCode[s.code] = s; });

const OPEN_STATUS = ["受注", "出荷待ち"];
const INCOMING_STATUS = ["承認済", "発注済"];

const planQtyByProduct = {};
plans.forEach(function (p) {
  planQtyByProduct[p.productCode] = (planQtyByProduct[p.productCode] || 0) + p.planQty;
});

const openQtyByProduct = {};
const orderedQtyByProduct = {};
orders.forEach(function (o) {
  if (String(o.deliveryDate).slice(0, 7) !== TARGET_MONTH) return;
  if (o.status === "キャンセル") return;
  orderedQtyByProduct[o.productCode] = (orderedQtyByProduct[o.productCode] || 0) + o.quantity;
  if (OPEN_STATUS.indexOf(o.status) >= 0) {
    openQtyByProduct[o.productCode] = (openQtyByProduct[o.productCode] || 0) + o.quantity;
  }
});

const invByProduct = {};
inventory.forEach(function (i) { invByProduct[i.productCode] = i; });

const incomingByProduct = {};
purchaseRequests.forEach(function (r) {
  if (INCOMING_STATUS.indexOf(r.status) < 0) return;
  if (String(r.requiredDate).slice(0, 7) > TARGET_MONTH) return;
  incomingByProduct[r.productCode] = (incomingByProduct[r.productCode] || 0) + r.quantity;
});

const shortageRows = products.map(function (p) {
  const inv = invByProduct[p.code] || { quantity: 0, reserved: 0, warehouse: "" };
  const available = inv.quantity - inv.reserved;
  const openQty = openQtyByProduct[p.code] || 0;
  const orderedQty = orderedQtyByProduct[p.code] || 0;
  const planQty = planQtyByProduct[p.code] || 0;
  const forecastRemain = Math.max(0, planQty - orderedQty);
  const demandQty = openQty + forecastRemain + p.safetyStock;
  const incomingQty = incomingByProduct[p.code] || 0;
  const supplyQty = available + incomingQty;
  const shortageQty = Math.max(0, demandQty - supplyQty);
  let suggestedQty = 0;
  if (shortageQty > 0) {
    suggestedQty = Math.ceil(shortageQty / p.lotSize) * p.lotSize;
    if (suggestedQty < p.moq) suggestedQty = p.moq;
  }
  const amount = suggestedQty * p.unitPrice;
  const supplier = supplierByCode[p.supplierCode] || {};
  return {
    productCode: p.code,
    productName: p.name,
    unit: p.unit,
    unitPrice: p.unitPrice,
    supplierCode: p.supplierCode,
    supplierName: supplier.name || "",
    leadTimeDays: supplier.leadTimeDays || 0,
    lotSize: p.lotSize,
    moq: p.moq,
    planQty: planQty,
    orderedQty: orderedQty,
    openOrderQty: openQty,
    forecastRemain: forecastRemain,
    safetyStock: p.safetyStock,
    availableQty: available,
    incomingQty: incomingQty,
    demandQty: demandQty,
    supplyQty: supplyQty,
    shortageQty: shortageQty,
    suggestedQty: suggestedQty,
    amount: amount,
    approvalRequired: amount >= THRESHOLD
  };
});
shortageRows.sort(function (a, b) { return b.amount - a.amount; });
const shortageAlerts = shortageRows.filter(function (r) { return r.shortageQty > 0; });

const inventoryRows = products.map(function (p) {
  const inv = invByProduct[p.code] || { quantity: 0, reserved: 0, warehouse: "" };
  const available = inv.quantity - inv.reserved;
  let stockStatus = "適正";
  if (available <= 0) stockStatus = "欠品";
  else if (available < p.safetyStock) stockStatus = available < p.safetyStock * 0.6 ? "不足" : "注意";
  return {
    productCode: p.code,
    productName: p.name,
    warehouse: inv.warehouse,
    quantity: inv.quantity,
    reserved: inv.reserved,
    availableQty: available,
    safetyStock: p.safetyStock,
    incomingQty: incomingByProduct[p.code] || 0,
    openOrderQty: openQtyByProduct[p.code] || 0,
    stockStatus: stockStatus
  };
});

const forecastGroups = {};
forecasts.forEach(function (f) {
  const key = f.customerCode + "|" + f.productCode + "|" + f.targetMonth;
  if (!forecastGroups[key]) forecastGroups[key] = [];
  forecastGroups[key].push(f);
});

const forecastRows = [];
Object.keys(forecastGroups).forEach(function (key) {
  const list = forecastGroups[key].slice().sort(function (a, b) { return a.revision - b.revision; });
  const last = list[list.length - 1];
  const prev = list.length > 1 ? list[list.length - 2] : null;
  const plan = plans.filter(function (p) {
    return p.customerCode === last.customerCode && p.productCode === last.productCode;
  })[0];
  const customer = customerByCode[last.customerCode] || {};
  const product = productByCode[last.productCode] || {};
  const row = {
    customerCode: last.customerCode,
    customerName: customer.name || "",
    productCode: last.productCode,
    productName: product.name || "",
    targetMonth: last.targetMonth,
    revision: last.revision,
    revisionCount: list.length,
    previousRevision: prev ? prev.revision : null,
    previousQty: prev ? prev.quantity : 0,
    newQty: last.quantity,
    delta: prev ? last.quantity - prev.quantity : 0,
    receivedDate: last.receivedDate,
    note: last.note || "",
    planId: plan ? plan.planId : null,
    planQty: plan ? plan.planQty : 0,
    updatedBy: plan ? plan.updatedBy : "",
    history: list.map(function (f) {
      return { revision: f.revision, quantity: f.quantity, receivedDate: f.receivedDate, note: f.note || "" };
    })
  };
  forecastRows.push(row);
});
forecastRows.sort(function (a, b) { return b.delta - a.delta; });
const forecastIncreases = forecastRows.filter(function (r) { return r.delta > 0; });

const pendingApprovals = purchaseRequests.filter(function (r) { return r.status === "承認待ち"; });
const planAmount = plans.reduce(function (sum, p) {
  const product = productByCode[p.productCode] || { unitPrice: 0 };
  return sum + p.planQty * product.unitPrice;
}, 0);
const inventoryValue = inventory.reduce(function (sum, i) {
  const product = productByCode[i.productCode] || { unitCost: 0 };
  return sum + (i.quantity - i.reserved) * product.unitCost;
}, 0);
const openOrderTotal = orders.reduce(function (sum, o) {
  if (String(o.deliveryDate).slice(0, 7) !== TARGET_MONTH) return sum;
  if (OPEN_STATUS.indexOf(o.status) < 0) return sum;
  return sum + o.quantity;
}, 0);
const purchaseAmountTotal = purchaseRequests.reduce(function (sum, r) {
  return r.status === "却下" ? sum : sum + r.amount;
}, 0);

return {
  asOf: AS_OF,
  targetMonth: TARGET_MONTH,
  currency: CURRENCY,
  approvalThreshold: THRESHOLD,
  kpis: {
    planAmount: planAmount,
    openOrderQty: openOrderTotal,
    inventoryValue: inventoryValue,
    shortageSkuCount: shortageAlerts.length,
    shortageAmount: shortageAlerts.reduce(function (sum, r) { return sum + r.amount; }, 0),
    approvalRequiredCount: shortageAlerts.filter(function (r) { return r.approvalRequired; }).length,
    forecastIncreaseCount: forecastIncreases.length,
    pendingApprovalCount: pendingApprovals.length,
    pendingApprovalAmount: pendingApprovals.reduce(function (sum, r) { return sum + r.amount; }, 0),
    purchaseRequestCount: purchaseRequests.length,
    purchaseAmountTotal: purchaseAmountTotal,
    supplierResponseWaiting: supplierResponses.filter(function (r) { return r.status === "回答待ち"; }).length
  },
  forecastIncreases: forecastIncreases,
  forecastRows: forecastRows,
  shortageAlerts: shortageAlerts,
  shortageRows: shortageRows,
  inventoryRows: inventoryRows,
  plans: plans,
  orders: orders,
  purchaseRequests: purchaseRequests,
  pendingApprovals: pendingApprovals,
  supplierResponses: supplierResponses,
  customers: customers,
  suppliers: suppliers,
  products: products,
  formula: "不足 = 受注残 + 内示残 + 安全在庫 − (有効在庫 + 入荷予定)"
};

})();
console.log(JSON.stringify({inc:result.forecastIncreases.map(r=>[r.customerName,r.productName,r.previousQty,r.newQty,r.delta]), kpi:result.kpis.forecastIncreaseCount, rows:result.forecastRows.length}, null, 1));
