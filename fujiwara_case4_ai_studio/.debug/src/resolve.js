const upNeeds = $context.$nodes.EXTRACT_NEEDS.$output || {};
const needs = upNeeds.result && typeof upNeeds.result === 'object' ? upNeeds.result : upNeeds;
const queries = ($context.$nodes.BUILD_QUERIES.$output || {}).result || {};
const custOut = $context.$nodes.FETCH_CUSTOMER.$output || {};
const itemsOut = $context.$nodes.FETCH_ITEMS.$output || {};
const stockOut = $context.$nodes.FETCH_STOCK.$output || {};
const aslOut = $context.$nodes.FETCH_ASL.$output || {};

const issues = [];
const warnings = [];
const trim = function (v) {
  return String(v == null ? '' : v).replace(/^\s+|\s+$/g, '');
};
const upper = function (v) {
  return trim(v).toUpperCase();
};
const rowsOf = function (o) {
  if (!o) {
    return [];
  }
  if (Array.isArray(o.items)) {
    return o.items;
  }
  if (o.result && Array.isArray(o.result.items)) {
    return o.result.items;
  }
  return [];
};

// 1. 得意先（Fusion CRM アカウント）
const customerName = trim(queries.customerName || needs.customerName);
const accounts = rowsOf(custOut);
let account = null;
for (let i = 0; i < accounts.length; i += 1) {
  if (trim(accounts[i].OrganizationName).toLowerCase() === customerName.toLowerCase()) {
    account = accounts[i];
    break;
  }
}
if (!account && accounts.length > 0) {
  account = accounts[0];
}
if (!account) {
  issues.push('Fusion の得意先（アカウント）に一致する顧客が見つかりません: ' + customerName);
}

// 顧客別の受注設定（Fusion 環境のマスタ設定: Supremo US Business Unit の請求先・出荷先・価格戦略）
const PROFILES = {
  '100000471905962': {
    businessUnitId: 300000180010546,
    businessUnitName: 'Supremo US Business Unit',
    buyingPartyId: 100000471905962,
    partyNumber: '22108',
    billToAccountId: 300000180483114,
    billToSiteUseId: 300000180483118,
    shipToSiteId: 300000180483116,
    pricingStrategyId: 300000180482864,
    pricingSegmentCode: 'SPFC1',
    currency: 'USD'
  }
};
let profile = null;
if (account) {
  profile = PROFILES[String(account.PartyId)] || null;
  if (!profile) {
    issues.push('顧客 ' + trim(account.OrganizationName) + ' の請求先・出荷先・価格戦略設定が未登録のため、販売注文を登録できません。');
  }
}

// 2. 品目マスタ
const masterRows = rowsOf(itemsOut);
const masterByNumber = {};
for (let i = 0; i < masterRows.length; i += 1) {
  const r = masterRows[i];
  const key = upper(r.ItemNumber);
  if (!key) {
    continue;
  }
  const cur = masterByNumber[key];
  if (!cur || (r.OrganizationCode === '000' && cur.OrganizationCode !== '000')) {
    masterByNumber[key] = r;
  }
}

// 3. 在庫（itemQuantitySummaries）
const stockRows = rowsOf(stockOut);
const stockByItemId = {};
for (let i = 0; i < stockRows.length; i += 1) {
  const r = stockRows[i];
  const id = String(r.InventoryItemId == null ? '' : r.InventoryItemId);
  if (!id) {
    continue;
  }
  const availText = String(r.AvailableToTransact == null ? '' : r.AvailableToTransact).split(',')[0];
  const availNum = parseFloat(availText);
  const onhand = Number(r.OnhandQuantity || 0);
  const cur = stockByItemId[id] || { onHand: 0, available: 0, hasAvailable: false, organizations: [] };
  cur.onHand += onhand;
  if (!isNaN(availNum)) {
    cur.available += availNum;
    cur.hasAvailable = true;
  }
  if (r.OrganizationCode && cur.organizations.indexOf(r.OrganizationCode) < 0) {
    cur.organizations.push(r.OrganizationCode);
  }
  stockByItemId[id] = cur;
}

// 4. 購買先（ASL: Supremo US Business Unit の Approved エントリ）
const aslRows = rowsOf(aslOut);
const aslByItemId = {};
for (let i = 0; i < aslRows.length; i += 1) {
  const r = aslRows[i];
  if (trim(r.ProcurementBU) !== 'Supremo US Business Unit') {
    continue;
  }
  if (r.Status && trim(r.Status) !== 'Approved') {
    continue;
  }
  const id = String(r.ItemId == null ? '' : r.ItemId);
  if (!id) {
    continue;
  }
  if (!aslByItemId[id]) {
    aslByItemId[id] = r;
  }
}

// 5. 明細照合
const reqItems = Array.isArray(queries.items) ? queries.items : [];
const lines = [];
for (let i = 0; i < reqItems.length; i += 1) {
  const req = reqItems[i] || {};
  const num = upper(req.itemNumber);
  const master = masterByNumber[num] || null;
  const itemId = master ? master.ItemId : null;
  const st = itemId != null && stockByItemId[String(itemId)]
    ? stockByItemId[String(itemId)]
    : { onHand: 0, available: 0, hasAvailable: false, organizations: [] };
  const available = st.hasAvailable ? st.available : st.onHand;
  const quantity = Number(req.quantity || 0);
  const shortage = Math.max(0, quantity - available);
  const asl = itemId != null ? (aslByItemId[String(itemId)] || null) : null;
  if (!master) {
    issues.push('Fusion の品目マスタに品目が見つかりません: ' + num);
  } else if (asl && shortage > 0) {
    // ok
  }
  if (master && shortage > 0 && !asl) {
    warnings.push('品目 ' + num + ' は Supremo US Business Unit の購買先（ASL）に登録がありません。購買申請は仕入先未設定で作成します。');
  }
  lines.push({
    lineNo: i + 1,
    requestedItemNumber: num,
    itemNumber: master ? master.ItemNumber : num,
    itemId: itemId,
    itemDescription: master ? trim(master.ItemDescription) : trim(req.itemName),
    itemName: trim(req.itemName),
    uom: master ? trim(master.PrimaryUOMValue) || 'Ea' : 'Ea',
    listPrice: master && master.ListPrice != null ? Number(master.ListPrice) : null,
    lifecycle: master ? trim(master.LifecyclePhaseValue) : '',
    quantity: quantity,
    available: available,
    shortage: shortage,
    organizations: st.organizations,
    supplier: asl ? {
      supplierId: asl.SupplierId,
      supplierName: asl.Supplier,
      supplierSiteId: asl.SupplierSiteId,
      supplierSite: asl.SupplierSite,
      procurementBU: asl.ProcurementBU
    } : null,
    matched: !!master
  });
}

const hasShortage = lines.some(function (l) {
  return l.shortage > 0;
});
const ready = issues.length === 0 && lines.length > 0;

const nowDigits = String($context.$system.$currentDateTime || '').replace(/[^0-9]/g, '');
const ymd = nowDigits.length >= 8 ? nowDigits.slice(0, 8) : '20260101';
const stamp = nowDigits.length >= 14 ? nowDigits.slice(0, 14) : ymd + '000000';
const today = ymd.slice(0, 4) + '-' + ymd.slice(4, 6) + '-' + ymd.slice(6, 8);
const requestedShipDate = trim(queries.requiredDate) || today;
const sourceNumber = 'AI4-SO-' + stamp;

let salesOrder = null;
let purchaseRequest = null;
let purchaseRequestPayload = '';

if (ready) {
  let totalQty = 0;
  for (let i = 0; i < lines.length; i += 1) {
    totalQty += lines[i].quantity;
  }
  salesOrder = {
    sourceNumber: sourceNumber,
    orderDate: today,
    requestedShipDate: requestedShipDate,
    currency: profile.currency,
    businessUnitName: profile.businessUnitName,
    lineCount: lines.length,
    totalQuantity: totalQty
  };
}

if (ready && hasShortage) {
  const prLines = [];
  let amount = 0;
  for (let i = 0; i < lines.length; i += 1) {
    const l = lines[i];
    if (!(l.shortage > 0)) {
      continue;
    }
    const price = l.listPrice != null ? l.listPrice : 0;
    amount += price * l.shortage;
    const line = {
      RequisitionLineSource: 'CATALOG',
      ItemId: l.itemId,
      ItemDescription: l.itemDescription,
      CategoryId: 300000047292805,
      LineTypeId: '1',
      Quantity: String(l.shortage),
      Price: String(price),
      CurrencyCode: profile.currency,
      UOMCode: 'zzu',
      DestinationTypeCode: 'INVENTORY',
      DestinationOrganizationId: 300000178584248,
      DeliverToLocationId: 300000180010715,
      RequesterId: 100000471765125,
      SourceTypeCode: 'EXTERNAL',
      RequestedDeliveryDate: requestedShipDate,
      NoteToSupplier: 'AI自動生成: 販売注文 ' + sourceNumber + ' の在庫不足分 / 品目 ' + l.itemNumber
    };
    if (l.supplier && l.supplier.supplierId) {
      line.SupplierId = l.supplier.supplierId;
      line.SupplierSiteId = l.supplier.supplierSiteId;
    }
    prLines.push(line);
  }
  const pr = {
    PreparerId: 100000471765125,
    RequisitioningBUId: 300000180010546,
    SourceApplicationCode: 'PWA',
    ExternallyManagedFlag: false,
    Description: '在庫不足分の購買申請（販売注文 ' + sourceNumber + '）',
    lines: prLines
  };
  purchaseRequestPayload = JSON.stringify(pr);
  purchaseRequest = {
    preparerName: 'Laura Petrova',
    requisitioningBU: 'Supremo US Business Unit',
    currency: profile.currency,
    lineCount: prLines.length,
    estimatedAmount: Math.round(amount * 100) / 100
  };
}

const salesOrderLines = ready ? lines.map(function (l) { return { ProductId: String(l.itemId), OrderedQuantity: l.quantity, OrderedUOMCode: l.uom || 'Ea', LineKey: '-1' }; }) : [];

return {
  ready: ready,
  requestedDateIso: requestedShipDate + 'T00:00:00Z',
  salesOrderLines: salesOrderLines,
  issues: issues,
  warnings: warnings,
  customer: account ? {
    partyId: account.PartyId,
    partyNumber: account.PartyNumber,
    organizationName: trim(account.OrganizationName),
    salesProfileNumber: account.SalesProfileNumber,
    salesProfileStatus: account.SalesProfileStatus,
    businessUnitName: profile ? profile.businessUnitName : '',
    currency: profile ? profile.currency : ''
  } : null,
  requiredDate: requestedShipDate,
  notes: trim(queries.notes),
  lines: lines,
  hasShortage: hasShortage,
  salesOrder: salesOrder,
  purchaseRequest: purchaseRequest,
  purchaseRequestPayload: purchaseRequestPayload
};
