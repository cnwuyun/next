import html
from pathlib import Path

FONT = "Meiryo, 'Yu Gothic UI', 'Yu Gothic', 'Noto Sans JP', sans-serif"
W = 2140
cols = {
    "c1": (30, 230), "c2": (300, 195), "c3": (545, 425), "c4": (1030, 270),
    "c5": (1380, 260), "c6": (1690, 190), "c7": (1920, 190),
}
PAL = {
    "input": ("#2563EB", "#EFF6FF", "#BFDBFE"),
    "code": ("#D97706", "#FFF7ED", "#FED7AA"),
    "read": ("#0F766E", "#ECFDF5", "#99F6E4"),
    "write": ("#7C3AED", "#F5F3FF", "#DDD6FE"),
    "report": ("#475569", "#F8FAFC", "#CBD5E1"),
    "cond": ("#B45309", "#FFFBEB", "#FCD34D"),
    "out": ("#0E7490", "#ECFEFF", "#A5F3FC"),
}

parts = []
geo = {}


def esc(t):
    return html.escape(str(t), quote=False)


def box(key, x, y, w, header, lines, style, hh=28, fs=10.5, lh=15, pad=10):
    color, bg, border = PAL[style]
    h = hh + 8 + len(lines) * lh + 6
    parts.append(f'<g>')
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{bg}" stroke="{border}" stroke-width="1.5"/>')
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="8" fill="{color}"/>')
    parts.append(f'<rect x="{x}" y="{y + hh - 8}" width="{w}" height="8" fill="{color}"/>')
    parts.append(f'<text x="{x + pad}" y="{y + 19}" font-family="{FONT}" font-size="13" font-weight="700" fill="#FFFFFF">{esc(header)}</text>')
    ty = y + hh + 15
    parts.append(f'<text x="{x + pad}" y="{ty}" font-family="{FONT}" font-size="{fs}" fill="#1F2937">')
    for i, ln in enumerate(lines):
        dy = 0 if i == 0 else lh
        parts.append(f'<tspan x="{x + pad}" dy="{dy}">{esc(ln)}</tspan>')
    parts.append('</text></g>')
    geo[key] = {"x": x, "y": y, "w": w, "h": h, "cy": y + h / 2, "cx": x + w / 2, "r": x + w, "b": y + h, "t": y}
    return geo[key]


def arrow(d, color="#334155", label=None, lx=None, ly=None):
    parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.8" marker-end="url(#arrow)"/>')
    if label:
        parts.append(f'<text x="{lx}" y="{ly}" font-family="{FONT}" font-size="9.5" fill="#334155" paint-order="stroke" stroke="#FFFFFF" stroke-width="3">{esc(label)}</text>')


parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="1500" viewBox="0 0 {W} 1500" font-family="{FONT}">')
parts.append('<defs>'
             '<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
             '<path d="M 0 0 L 10 5 L 0 10 z" fill="#334155"/></marker>'
             '<filter id="shadow" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-opacity="0.12"/></filter>'
             '</defs>')
parts.append(f'<rect x="0" y="0" width="{W}" height="1500" fill="#F8FAFC"/>')

# Title
parts.append(f'<text x="30" y="40" font-family="{FONT}" font-size="26" font-weight="700" fill="#0F172A">受注・購買申請自動生成（Fusion実データ）｜データ関連図</text>')
parts.append(f'<text x="30" y="66" font-family="{FONT}" font-size="12.5" fill="#475569">Workflow: AUTO_SO_PR_FROM_NEEDS_FUSION ／ 環境: eqkz-dev20（Supremo US Business Unit・USD）／ AI Studio の Business Object ノードで Fusion を参照・登録</text>')

# Legend
parts.append('<rect x="1370" y="14" width="740" height="52" rx="8" fill="#FFFFFF" stroke="#CBD5E1"/>')
legend = [("input", "入力・LLM"), ("code", "CODE・条件"), ("read", "Fusion 読取（BO）"), ("write", "Fusion 書込（BO）"), ("report", "LLM レポート"), ("out", "成果物出力")]
lx = 1384
for st, name in legend:
    c, _, _ = PAL[st]
    parts.append(f'<rect x="{lx}" y="24" width="13" height="13" rx="3" fill="{c}"/>')
    parts.append(f'<text x="{lx + 18}" y="35" font-family="{FONT}" font-size="11" fill="#1F2937">{esc(name)}</text>')
    lx += 122 if st != "report" else 128

# Column headers
headers = [
    ("c1", "① 入力・抽出", "input"), ("c2", "② 検索条件の生成", "code"),
    ("c3", "③ Fusion 参照データ（BO 読取）", "read"), ("c4", "④ 照合・判定", "code"),
    ("c5", "⑤ Fusion 登録（BO 書込）", "write"), ("c6", "⑥ LLM レポート", "report"),
    ("c7", "⑦ 出力", "out"),
]
for ck, label, st in headers:
    x, w = cols[ck]
    c, bg, bd = PAL[st]
    parts.append(f'<rect x="{x}" y="92" width="{w}" height="30" rx="6" fill="{bg}" stroke="{bd}"/>')
    parts.append(f'<text x="{x + w / 2}" y="112" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{c}">{esc(label)}</text>')

# --- Column 1
inp = box("input", 40, 160, 210, "依頼メッセージ", [
    "$inputMessage（自由文）",
    "・顧客名（例: Sykes Gym）",
    "・品目番号／型番（例: FIT2000）",
    "・数量（例: 100台）",
    "・希望納期（任意・YYYY-MM-DD）",
], "input")
ext = box("extract", 40, 325, 210, "EXTRACT_NEEDS（LLM）", [
    "抽出結果（JSON）:",
    "・customerName",
    "・requiredDate",
    "・notes",
    "・items[{ itemNumber,",
    "    itemName, quantity }]",
    "例:",
    ' customerName="Sykes Gym"',
    ' requiredDate="2027-01-31"',
    ' items=[{ itemNumber:"FIT2000",',
    '          itemName:"FIT2000",',
    "          quantity:100 }]",
], "input")

# --- Column 2
bq = box("build", 300, 300, 195, "BUILD_QUERIES（CODE）", [
    "入力: EXTRACT_NEEDS 抽出JSON",
    "出力:",
    "・customerName",
    "・itemPrefix（品目番号の共通接頭辞）",
    "・itemsQuery =",
    "   ItemNumber LIKE",
    "   'FIT2000%'",
    "・stockFilter = 同上",
    "・aslQuery =",
    "   Item LIKE",
    "   'FIT2000%'",
    "・items[]（正規化済み明細）",
    "・issues[]（顧客名・品目番号の不足）",
    "例: FIT2000 → 接頭辞 FIT2000",
], "code")

# --- Column 3
cust = box("customer", 545, 160, 425, "得意先（Accounts）", [
    "BO: ORA_CX_SALESFORCE_ACCOUNTSDSHRZ",
    "    / getAccountsByAccountName",
    "条件: OrganizationName ≒ customerName",
    "項目: PartyId, PartyNumber, OrganizationName,",
    "      SalesProfileNumber, SalesProfileStatus",
    "例: Sykes Gym ｜ PartyId 100000471905962 ｜ PartyNumber 22108",
], "read")
items = box("items", 545, 320, 425, "品目マスタ（itemsV2）", [
    "BO: ORA_SCM_PRODUCTMAN_BOMCOMPONENTITEMDETAILS",
    "    / GetItemsByQuery（q=ItemNumber LIKE '…%', pLimit=12）",
    "項目: ItemId, ItemNumber, ItemDescription,",
    "      PrimaryUOMValue, ListPrice, OrganizationCode",
    "例: FIT2000 ｜ ItemId 300000180065744",
    "    名称 FIT 2000 Treadmill ｜ 定価 1800 ｜ 単位 Ea",
], "read")
stock = box("stock", 545, 497, 425, "在庫サマリ（itemQuantitySummaries）", [
    "BO: ORA_SCM_INVENTORYM_ITEMQUANTITYSUMMARIES",
    "    / getall_itemQuantitySummaries",
    "条件: QueryParam = ItemNumber LIKE '…%'",
    "項目: InventoryItemId, ItemNumber, OrganizationCode,",
    '      AvailableToTransact（例 "41,,41"）',
    "例: FIT2000（org 510）→ 引当可能在庫 41",
], "read")
asl = box("asl", 545, 674, 425, "購買先リスト（ASL）", [
    "BO: ORA_PRC_SOURCING_ASL_ENTRIES_DETAILS",
    "    / getall_procurementApprovedSupplierListEntries",
    "条件: q=Item LIKE '…%'",
    "項目: ItemId, SupplierId, Supplier, SupplierSiteId,",
    "      SupplierSite, ProcurementBU, Status",
    "絞込: ProcurementBU='Supremo US Business Unit'",
    "     かつ Status='Approved' かつ ItemId 一致",
    "例: FIT2000 → 該当なし（ASL未登録→注意）",
], "read")

# --- Column 4
res = box("resolve", 1030, 160, 270, "RESOLVE（CODE）", [
    "① 得意先照合",
    "  OrganizationName = customerName",
    "  → 顧客プロファイル:",
    "   BU 300000180010546",
    "   BillTo Acct 300000180483114",
    "        SiteUse 300000180483118",
    "   ShipTo Site 300000180483116",
    "   Pricing 300000180482864（SPFC1）",
    "   通貨 USD ／ 現状 Sykes Gym のみ",
    "② 品目照合: ItemNumber 一致",
    "③ 在庫照合: InventoryItemId = ItemId",
    "   → 引当可能在庫（品目単位で合算）",
    "④ 購買先照合: ItemId＋BU＋Approved",
    "⑤ 不足数 = max(0, 注文数量 − 引当可能在庫)",
    "   例: FIT2000 100 − 41 = 不足 59",
    "出力:",
    "  ready / issues[] / warnings[]",
    "  lines[]（数量・引当可能・不足・仕入先）",
    "  hasShortage ／ salesOrderLines[]",
    "  purchaseRequestPayload",
], "code", fs=10)
crd = box("check_ready", 1030, 560, 270, "CHECK_READY（CONDITION）", ["ready === true ?"], "cond", hh=24, fs=11, lh=14)
csh = box("check_shortage", 1030, 650, 270, "CHECK_SHORTAGE（CONDITION）", ["hasShortage === true ?"], "cond", hh=24, fs=11, lh=14)

# --- Column 5
so = box("so", 1380, 160, 260, "CREATE_SALES_ORDER（BO）", [
    "BO: ORA_SCM_ORDERMANAG_CREATEORDERHEAD",
    "    / Create_NewSalesOrder_DSPREP",
    "POST /fscmRestApi/.../omSalesOrders",
    "入力:",
    " pBusinessUnitId 300000180010546",
    " pBuyingPartyId 100000471905962",
    " pTxnCurrencyCode USD",
    " pAppliedCurrencyCode USD",
    " pRequestedDate 2027-01-31T00:00:00Z",
    " pBillToAccountId 300000180483114",
    " pBillToAccountSiteUseId 300000180483118",
    " pShipToPartyId 100000471905962",
    " pShipToPartySiteId 300000180483116",
    " pShipToContactId 100000471906855",
    " pLines ← salesOrderLines",
    "   [{ProductId, OrderedQuantity,",
    "     OrderedUOMCode, LineKey}]",
    "結果例: OrderNumber 98566",
    " HeaderId 300000343980360",
    " ProductId 300000180065744 ×100 Ea",
], "write", fs=10)
pr = box("pr", 1380, 535, 260, "CREATE_PURCHASE_REQUEST（BO）", [
    "BO: ORA_PRC_SSP_PURCHASEREQUISI",
    "    / create_purchase_requisition",
    "POST /fscmRestApi/.../purchaseRequisitions",
    "入力（payload_body）:",
    " PreparerId / RequesterId",
    "   100000471765125（Laura Petrova）",
    " RequisitioningBUId 300000180010546",
    " SourceApplicationCode PWA",
    " ExternallyManagedFlag false",
    " lines[] ← 不足明細（shortage > 0）:",
    "  ItemId / Quantity=不足数",
    "  Price=ListPrice / CurrencyCode USD",
    "  UOMCode zzu / LineTypeId 1",
    "  RequisitionLineSource CATALOG",
    "  DestinationTypeCode INVENTORY",
    "  DestinationOrganizationId 300000178584248",
    "  DeliverToLocationId 300000180010715",
    "  CategoryId 300000047292805",
    "  RequestedDeliveryDate /",
    "  SupplierId・SupplierSiteId（ASL時のみ）",
    "結果例: Requisition 381718",
    " HeaderId 300000343980407 / Incomplete",
    " FIT2000 ×59 @1800 USD",
], "write", fs=10)

# --- Column 6
rr = box("report_result", 1690, 160, 190, "REPORT_RESULT（LLM）", [
    "販売注文・購買申請",
    " 作成結果レポート",
    "入力: 依頼文 / RESOLVE結果 /",
    "  CREATE_SALES_ORDER応答 /",
    "  CREATE_PURCHASE_REQUEST応答",
], "report", fs=10)
rn = box("report_no", 1690, 322, 190, "REPORT_NO_SHORTAGE", [
    "（LLM）販売注文 作成結果",
    "（在庫十分・購買申請なし）",
    "入力: 依頼文 / RESOLVE結果 /",
    "  CREATE_SALES_ORDER応答",
], "report", fs=10.5)
ri = box("report_issues", 1690, 860, 190, "REPORT_ISSUES（LLM）", [
    "販売注文・購買申請",
    " 作成結果（未実行）",
    "入力: 依頼文 / RESOLVE結果",
    "出力: 理由・抽出内容・",
    "  次のアクション",
], "report", fs=10)

# --- Column 7
out = box("output", 1920, 300, 190, "業務レポート（日本語）", [
    "・販売注文: 受注番号・顧客・BU・",
    "  通貨・希望納期・明細表",
    "  （数量/引当可能在庫/不足数）",
    "・購買申請: 申請番号・作成者・BU・",
    "  明細表（不足数/定価/仕入先）・",
    "  ステータス",
    "・不足根拠: 不足数 = 注文数量 −",
    "  引当可能在庫",
    "・注意事項（ASL未登録 等）",
    "・登録失敗時の内容",
    "・次のアクション",
], "out", fs=10)

# --- Arrows
arrow(f"M{inp['cx']},{inp['b']} V{ext['t']}")
arrow(f"M{ext['r']},430 H{bq['x']}")
# build -> reads
arrow(f"M{bq['r']},345 H508 V{cust['cy']} H{cust['x']}", label="customerName", lx=497, ly=338)
arrow(f"M{bq['r']},390 H518 V{items['cy']} H{items['x']}", label="itemsQuery", lx=497, ly=383)
arrow(f"M{bq['r']},455 H528 V{stock['cy']} H{stock['x']}", label="stockFilter", lx=497, ly=448)
arrow(f"M{bq['r']},515 H538 V{asl['cy']} H{asl['x']}", label="aslQuery", lx=497, ly=508)
# reads -> resolve
arrow(f"M{cust['r']},230 H985 V245 H{res['x']}")
arrow(f"M{items['r']},400 H995 V320 H{res['x']}")
arrow(f"M{stock['r']},577 H1005 V400 H{res['x']}")
arrow(f"M{asl['r']},769 H1015 V480 H{res['x']}")
# resolve -> check_ready
arrow(f"M{res['cx']},{res['b']} V{crd['t']}")
# check_ready true -> SO
arrow(f"M{crd['r']},580 H1312 V300 H{so['x']}", label="true", lx=1316, ly=572)
# SO -> check_shortage
arrow(f"M{so['x']},470 H1335 V{csh['cy']} H{csh['r']}")
# check_shortage true -> PR
arrow(f"M{csh['r']},670 H1352 V733 H{pr['x']}", label="true", lx=1316, ly=662)
# check_ready false -> report_issues
arrow(f"M{crd['r']},594 H1372 V950 H{ri['x']}", label="false", lx=1318, ly=612)
# check_shortage false -> report_no_shortage
arrow(f"M{csh['cx']},{csh['b']} V965 H1662 V{rn['cy']} H{rn['x']}", label="false", lx=csh['cx'] + 8, ly=720)
# SO -> report_result
arrow(f"M{so['r']},240 H{rr['x']}", label="受注応答", lx=1642, ly=232)
# SO -> report_no_shortage
arrow(f"M{so['r']},400 H{rn['x']}", label="受注応答", lx=1642, ly=392)
# PR -> report_result
arrow(f"M{pr['r']},620 H1668 V310 H{rr['x']}")
# reports -> output
arrow(f"M{rr['r']},{rr['cy']:.0f} H1888 V380 H{out['x']}")
arrow(f"M{rn['r']},{rn['cy']:.0f} H1894 V440 H{out['x']}")
arrow(f"M{ri['r']},{ri['cy']:.0f} H1900 V480 H{out['x']}")

# --- Table
ty0 = 1090
parts.append(f'<text x="30" y="{ty0}" font-family="{FONT}" font-size="15" font-weight="700" fill="#0F172A">データ対応・結合キー一覧（Join / マッピング）</text>')
tx = 30
tw = 2085
thead_y = ty0 + 10
parts.append(f'<rect x="{tx}" y="{thead_y}" width="{tw}" height="28" fill="#1E293B"/>')
tcols = [
    ("データ", 45), ("取得先 BO / 関数", 250), ("結合キー・条件", 760), ("主な項目", 1250), ("利用先", 1815),
]
for name, cx in tcols:
    parts.append(f'<text x="{cx}" y="{thead_y + 19}" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#FFFFFF">{esc(name)}</text>')

rows = [
    (
        ["得意先（Accounts）"],
        ["BO: ORA_CX_SALESFORCE_ACCOUNTSDSHRZ", "     / getAccountsByAccountName"],
        ["OrganizationName = customerName（完全一致優先）"],
        ["PartyId, PartyNumber, OrganizationName,", "SalesProfileNumber, SalesProfileStatus"],
        ["RESOLVE → 顧客プロファイル", "（BillTo / ShipTo / Pricing）"],
    ),
    (
        ["品目マスタ（itemsV2）"],
        ["BO: ORA_SCM_PRODUCTMAN_BOMCOMPONENTITEMDETAILS", "     / GetItemsByQuery"],
        ["ItemNumber LIKE '接頭辞%'（pLimit=12 親品目）"],
        ["ItemId, ItemNumber, ItemDescription,", "PrimaryUOMValue, ListPrice, OrganizationCode"],
        ["RESOLVE → 明細照合・不足判定"],
    ),
    (
        ["在庫サマリ", "（itemQuantitySummaries）"],
        ["BO: ORA_SCM_INVENTORYM_ITEMQUANTITYSUMMARIES", "     / getall_itemQuantitySummaries"],
        ["InventoryItemId = ItemId（品目ごとに合算）"],
        ["AvailableToTransact（先頭数値）,", "OrganizationCode, ItemNumber"],
        ["RESOLVE → 引当可能在庫・不足数"],
    ),
    (
        ["購買先リスト（ASL）"],
        ["BO: ORA_PRC_SOURCING_ASL_ENTRIES_DETAILS", "     / getall_procurementApprovedSupplierListEntries"],
        ["ItemId 一致 ＋ ProcurementBU='Supremo US Business Unit'", "＋ Status='Approved'"],
        ["SupplierId, Supplier, SupplierSiteId,", "SupplierSite, ProcurementBU, Status"],
        ["RESOLVE → 購買申請明細の仕入先", "・ASL未登録の注意"],
    ),
    (
        ["販売注文（omSalesOrders）"],
        ["BO: ORA_SCM_ORDERMANAG_CREATEORDERHEAD", "     / Create_NewSalesOrder_DSPREP"],
        ["lines.ProductId ← ItemId / OrderedQuantity ← 数量 /", "OrderedUOMCode ← 主単位（PrimaryUOMValue）"],
        ["OrderNumber, HeaderId, LineId, FulfillLineId,", "lines[]（OrderedQuantity, StatusCode 等）"],
        ["REPORT_RESULT /", "REPORT_NO_SHORTAGE"],
    ),
    (
        ["購買申請（purchaseRequisitions）"],
        ["BO: ORA_PRC_SSP_PURCHASEREQUISI", "     / create_purchase_requisition"],
        ["lines[shortage>0]: ItemId, Quantity ← 不足数,", "Price ← ListPrice, CurrencyCode USD"],
        ["Requisition, RequisitionHeaderId,", "DocumentStatus, lines[]"],
        ["REPORT_RESULT"],
    ),
]
y = thead_y + 28
for idx, row in enumerate(rows):
    nl = max(len(c) for c in row)
    rh = max(36, nl * 14 + 14)
    fill = "#FFFFFF" if idx % 2 == 0 else "#F1F5F9"
    parts.append(f'<rect x="{tx}" y="{y}" width="{tw}" height="{rh}" fill="{fill}" stroke="#E2E8F0"/>')
    for (cx, cell) in zip([c[1] for c in tcols], row):
        ty = y + 16
        parts.append(f'<text x="{cx}" y="{ty}" font-family="{FONT}" font-size="10.5" fill="#1F2937">')
        for i, ln in enumerate(cell):
            dy = 0 if i == 0 else 14
            parts.append(f'<tspan x="{cx}" dy="{dy}">{esc(ln)}</tspan>')
        parts.append('</text>')
    y += rh

footer_y = y + 28
parts.append(f'<text x="30" y="{footer_y}" font-family="{FONT}" font-size="10.5" fill="#475569">注: BO 呼び出しは AI Studio の Fusion 接続を利用。不足数 = max(0, 注文数量 − 引当可能在庫)。得意先プロファイル未登録・品目未一致などは CHECK_READY=false → REPORT_ISSUES（未実行報告）。</text>')

H = footer_y + 30
parts[0] = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">'
parts[2] = f'<rect x="0" y="0" width="{W}" height="{H}" fill="#F8FAFC"/>'
parts.append('</svg>')

target = Path("artifacts/architecture/agent-data-relationship-diagram.svg")
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text("\n".join(parts), encoding="utf-8")
print("wrote", target, target.stat().st_size, "height", H)
for k in ("input", "extract", "build", "customer", "items", "stock", "asl", "resolve", "check_ready", "check_shortage", "so", "pr", "report_result", "report_no", "report_issues", "output"):
    g = geo[k]
    print(k, g["x"], g["y"], g["w"], g["h"], "bottom", g["b"])
