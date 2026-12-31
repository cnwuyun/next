"""FIT5500_S の品目・在庫・ASL と Supremo US の購買申請サンプルを確認する読み取り専用プローブ。"""
import gzip
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "core" / "auth" / "fusion-oauth-authentication" / "scripts"))
import fusion_auth  # noqa: E402

props = fusion_auth.read_properties(REPO_ROOT / "core" / "auth" / "fusionEnv.properties")
token = str(fusion_auth.get_access_token(props))
base = props["restBaseUrl"].rstrip("/")


def call(path, params=None, timeout=90):
    url = base + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            status = resp.status
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        status = exc.code
    except Exception as exc:  # noqa: BLE001
        return 0, f"ERR {exc}"
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    text = raw.decode("utf-8", errors="replace")
    try:
        return status, json.loads(text)
    except Exception:  # noqa: BLE001
        return status, text[:400]


st, body = call("/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "ItemNumber = 'FIT5500_S'", "onlyData": "true", "limit": "10"})
print("ITEM FIT5500_S", st, json.dumps(body, ensure_ascii=False)[:1200] if isinstance(body, dict) else body, flush=True)

st, body = call("/fscmRestApi/resources/11.13.18.05/itemQuantitySummaries", {"q": "ItemNumber = 'FIT5500_S'", "onlyData": "true", "limit": "10"})
print("IQS FIT5500_S", st, json.dumps(body, ensure_ascii=False)[:800] if isinstance(body, dict) else body, flush=True)

st, body = call("/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"onlyData": "true", "limit": "200"})
for r in (body.get("items", []) if isinstance(body, dict) else []):
    if r.get("Item") == "FIT5500_S":
        print("ASL FIT5500_S", json.dumps(r, ensure_ascii=False)[:1200], flush=True)

# Supremo US の購買申請で明細にアイテム/カテゴリ/組織などが入っているものを探す
st, body = call("/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"onlyData": "true", "limit": "50", "q": "RequisitioningBUId=300000180010546", "expand": "lines", "orderBy": "CreationDate:desc"})
items = body.get("items", []) if isinstance(body, dict) else []
print("SUPREMO PRs", st, len(items), flush=True)
for h in items[:3]:
    keys = ["RequisitionHeaderId", "Requisition", "PreparerId", "Preparer", "RequisitioningBUId", "DocumentStatus", "CurrencyCode", "FunctionalCurrencyCode", "Description", "SourceApplicationCode"]
    print(" HDR", {k: h.get(k) for k in keys if k in h}, flush=True)
    for ln in (h.get("lines") or [])[:2]:
        lk = ["LineNumber", "LineTypeId", "RequisitionLineSource", "ItemId", "Item", "ItemDescription", "CategoryId", "CategoryName", "Quantity", "UnitPrice", "Price", "CurrencyCode", "UOMCode", "SupplierId", "Supplier", "SupplierSiteId", "DeliveryDate", "DestinationOrganizationId", "DestinationTypeCode", "DeliverToLocationId", "RequesterId"]
        print("  LINE", {k: ln.get(k) for k in lk if k in ln}, flush=True)
        print("   DIST", json.dumps((ln.get("distributions") or [])[:1], ensure_ascii=False)[:700], flush=True)
