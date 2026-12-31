import glob
import json

p = glob.glob(".debug/atlas/workflows/auto_so_pr_from_needs_fusion/primary-path/test-data/*/recording-evidence.json")[0]
d = json.load(open(p, encoding="utf-8"))
nr = d["artifacts"]["nodeResponses"]

so = nr["CREATE_SALES_ORDER"]["response"]
print("SO keys", sorted(so.keys()))
print("SO scalar", {k: so.get(k) for k in so if isinstance(so.get(k), (str, int, float, bool)) or so.get(k) is None})
lines = so.get("lines")
print("SO lines type", type(lines).__name__, list(lines.keys()) if isinstance(lines, dict) else len(lines))
items = lines.get("items") if isinstance(lines, dict) else lines
print("SO line0 keys", sorted(items[0].keys())[:80])
keep = ["LineNumber", "LineId", "ProductNumber", "ItemNumber", "ItemDescription", "OrderedQuantity", "OrderedUOMCode", "UnitListPrice", "UnitSellingPrice", "LineTypeCode", "TransactionLineTypeCode", "StatusCode", "FulfillLineId", "ProductId", "PricingDate", "RequestedShipDate"]
print("SO line0 picked", {k: items[0].get(k) for k in keep if k in items[0]})
print("SO billTo", json.dumps(so.get("billToCustomer"), ensure_ascii=False)[:300])
print("SO shipTo", json.dumps(so.get("shipToCustomer"), ensure_ascii=False)[:300])

pr = nr["CREATE_PURCHASE_REQUEST"]["response"]
print("\nPR keys", sorted(pr.keys())[:120])
print("PR scalar", {k: pr.get(k) for k in pr if (isinstance(pr.get(k), (str, int, float, bool)) or pr.get(k) is None) and len(str(pr.get(k))) < 120})
pl = pr.get("lines")
print("PR lines type", type(pl).__name__, list(pl.keys()) if isinstance(pl, dict) else len(pl))
pitems = pl.get("items") if isinstance(pl, dict) else pl
if pitems:
    print("PR line0 keys", sorted(pitems[0].keys())[:80])
    pkeep = ["LineNumber", "Item", "ItemId", "ItemDescription", "Quantity", "Price", "CurrencyCode", "UOMCode", "LineTypeId", "RequisitionLineSource", "DestinationTypeCode", "DestinationOrganizationId", "Supplier", "SupplierId", "SupplierSite", "SupplierSiteId", "CategoryId", "CategoryName", "RequestedDeliveryDate", "DeliverToLocationId", "NoteToSupplier"]
    print("PR line0 picked", {k: pitems[0].get(k) for k in pkeep if k in pitems[0]})
