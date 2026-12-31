import glob
import json
from pathlib import Path

req_path = Path(".debug/atlas/workflows/auto_so_pr_from_needs_fusion/primary-path/test-data-request.json")
req = json.loads(req_path.read_text(encoding="utf-8"))
ev_path = glob.glob(".debug/atlas/workflows/auto_so_pr_from_needs_fusion/primary-path/test-data/*/recording-evidence.json")[0]
ev = json.loads(Path(ev_path).read_text(encoding="utf-8"))
nr = ev["artifacts"]["nodeResponses"]

out = req["replayDataPayloadTemplate"]
nodes = out["nodes"]

cust = nr["FETCH_CUSTOMER"]["response"]["items"][0]
cust_compact = {k: cust[k] for k in ("PartyId", "PartyNumber", "OrganizationName", "SalesProfileNumber", "SalesProfileStatus") if k in cust}
nodes["FETCH_CUSTOMER"]["response"] = {
    "count": 1, "hasMore": False, "limit": 1, "offset": 0, "links": [],
    "items": [cust_compact],
}

item_rows = []
for r in nr["FETCH_ITEMS"]["response"]["items"]:
    row = {}
    for k in ("ItemId", "OrganizationCode", "ItemNumber", "ItemDescription", "PrimaryUOMValue", "ListPrice", "LifecyclePhaseValue"):
        if k in r:
            row[k] = r[k]
    item_rows.append(row)
nodes["FETCH_ITEMS"]["response"] = {
    "count": len(item_rows), "hasMore": False, "limit": 12, "offset": 0, "totalResults": len(item_rows), "links": [],
    "items": item_rows,
}

so = nr["CREATE_SALES_ORDER"]["response"]
so_line = so["lines"]["items"][0]
so_items = []
for ln in so["lines"]["items"]:
    row = {}
    for k in ("FulfillLineId", "FulfillLineNumber", "LineId", "ProductId", "OrderedQuantity", "OrderedUOMCode",
              "TransactionLineTypeCode", "StatusCode", "SourceTransactionLineNumber", "SourceTransactionScheduleId",
              "SourceTransactionSystem", "SourceTransactionNumber"):
        if k in ln and ln[k] is not None:
            row[k] = ln[k]
    so_items.append(row)
so_bill = {k: so["billToCustomer"]["items"][0][k] for k in ("CustomerAccountId", "PartyId", "SiteUseId") if k in so["billToCustomer"]["items"][0]}
so_ship = {k: so["shipToCustomer"]["items"][0][k] for k in ("PartyId", "SiteId", "ContactId") if k in so["shipToCustomer"]["items"][0]}
nodes["CREATE_SALES_ORDER"]["response"] = {
    "HeaderId": so.get("HeaderId"),
    "OrderNumber": so.get("OrderNumber"),
    "PricingDate": so.get("PricingDate"),
    "billToCustomer": {"count": 1, "hasMore": False, "limit": 1, "offset": 0, "links": [], "items": [so_bill]},
    "shipToCustomer": {"count": 1, "hasMore": False, "limit": 1, "offset": 0, "links": [], "items": [so_ship]},
    "lines": {"count": len(so_items), "hasMore": False, "limit": len(so_items), "offset": 0, "links": [], "items": so_items},
}

pr = nr["CREATE_PURCHASE_REQUEST"]["response"]
pr_line = pr["lines"]["items"][0]
pr_row = {}
for k in ("LineNumber", "Item", "ItemId", "ItemDescription", "Quantity", "Price", "CurrencyCode", "UOMCode",
          "LineTypeId", "RequisitionLineSource", "DestinationTypeCode", "DestinationOrganizationId", "CategoryId",
          "CategoryName", "RequestedDeliveryDate", "DeliverToLocationId", "LineStatus", "NoteToSupplier"):
    if k in pr_line and pr_line[k] is not None:
        pr_row[k] = pr_line[k]
pr_compact = {}
for k in ("RequisitionHeaderId", "Requisition", "DocumentStatus", "DocumentStatusCode", "Preparer", "PreparerId",
          "PreparerEmail", "RequisitioningBU", "RequisitioningBUId", "SourceApplicationCode", "Description",
          "CreationDate", "ExternallyManagedFlag"):
    if k in pr and pr[k] is not None:
        pr_compact[k] = pr[k]
pr_compact["lines"] = {"count": 1, "hasMore": False, "limit": 1, "offset": 0, "links": [], "items": [pr_row]}
nodes["CREATE_PURCHASE_REQUEST"]["response"] = pr_compact

for k, v in nodes.items():
    size = len(json.dumps(v["response"], ensure_ascii=False).encode("utf-8"))
    print(k, "response bytes", size, "capture", v.get("capture"))

target = Path(req["continuation"]["temporaryTestDataPath"])
target.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("wrote", target, target.stat().st_size)
