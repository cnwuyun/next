"""Supremo US の既存購買申請から UOM・宛先タイプ・ExternallyManagedFlag 等の実値を確認する読み取り専用プローブ。"""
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


def call(path, params=None, timeout=60):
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


st, body = call("/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"onlyData": "true", "limit": "5", "q": "RequisitioningBUId=300000180010546", "expand": "lines", "orderBy": "CreationDate:desc"})
items = body.get("items", []) if isinstance(body, dict) else []
print("SUPREMO PRs", st, len(items))
want_h = ["RequisitionHeaderId", "Requisition", "PreparerId", "RequisitioningBUId", "CurrencyCode", "ExternallyManagedFlag", "SourceApplicationCode", "DocumentStatus", "Description"]
want_l = ["LineNumber", "LineTypeId", "RequisitionLineSource", "ItemId", "Item", "ItemDescription", "CategoryId", "Quantity", "Price", "UnitPrice", "CurrencyCode", "UOMCode", "DestinationTypeCode", "DestinationOrganizationId", "DeliverToLocationId", "RequesterId", "ExternallyManagedFlag", "SourceTypeCode", "BudgetDate"]
for h in items[:4]:
    print(" HDR", {k: h.get(k) for k in want_h if k in h})
    for ln in (h.get("lines") or [])[:2]:
        print("  LINE", {k: ln.get(k) for k in want_l if k in ln})
        print("   DIST", json.dumps((ln.get("distributions") or [])[:1], ensure_ascii=False)[:600])
        print("   ALLKEYS", [k for k in ln.keys() if "Extern" in k or "Flag" in k or "UOM" in k or "Destination" in k][:20])
