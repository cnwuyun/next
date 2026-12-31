import glob
import json
import re

p = glob.glob(".debug/atlas/workflows/auto_so_pr_from_needs_fusion/primary-path/test-data/*/recording-evidence.json")[0]
d = json.load(open(p, encoding="utf-8"))
nr = d["artifacts"]["nodeResponses"]

so = nr["CREATE_SALES_ORDER"]["response"]
line = so["lines"]["items"][0]
pat = re.compile(r"(ProductNumber|ItemNumber|ItemDescription|UnitList|UnitSell|OrderedQuantity|Status|LineNumber|LineId|FulfillLineId|ProductId|Currency|OrderedUOM|TransactionLineType|RequestedShip|OrderedDate|SourceTransaction)", re.I)
print("SO line matched:", {k: line[k] for k in line if pat.search(k) and not isinstance(line[k], (dict, list))})


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in ("@context", "links") and not isinstance(v, dict) and not isinstance(v, list) or k in ()}
    return o


for side in ("billToCustomer", "shipToCustomer"):
    it = so[side]["items"][0]
    scalar = {k: v for k, v in it.items() if isinstance(v, (str, int, float, bool)) or v is None}
    print(side, {k: scalar[k] for k in list(scalar.keys())[:40] if scalar[k] is not None})

pr = nr["CREATE_PURCHASE_REQUEST"]["response"]
pl = pr["lines"]["items"][0]
scalar = {k: v for k, v in pl.items() if (isinstance(v, (str, int, float, bool)) or v is None) and v is not None}
keys = ["LineNumber", "Item", "ItemId", "ItemDescription", "Quantity", "Price", "CurrencyCode", "UOMCode", "LineTypeId", "RequisitionLineSource", "DestinationTypeCode", "DestinationOrganizationId", "Supplier", "SupplierId", "SupplierSite", "SupplierSiteId", "CategoryId", "CategoryName", "RequestedDeliveryDate", "DeliverToLocationId", "NoteToSupplier", "Status", "LineStatus", "Amount"]
print("PR line picked:", {k: scalar.get(k) for k in keys if k in scalar})

fc = nr["FETCH_CUSTOMER"]["response"]["items"][0]
print("CUST picked:", {k: fc.get(k) for k in ("PartyId", "PartyNumber", "OrganizationName", "SalesProfileNumber", "SalesProfileStatus")})
fi = nr["FETCH_ITEMS"]["response"]["items"]
print("ITEMS rows", len(fi))
for r in fi:
    print("  ", {k: r.get(k) for k in ("ItemId", "OrganizationCode", "ItemNumber", "ItemDescription", "PrimaryUOMValue", "ListPrice", "LifecyclePhaseValue")})
