"""ASL の分布と在庫の分布を確認する読み取り専用プローブ。"""
import collections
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
        return status, text[:500]


st, body = call("/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"onlyData": "true", "limit": "500", "q": "Status='Approved'"})
items = body.get("items", []) if isinstance(body, dict) else []
print("ASL", st, "count", len(items), "hasMore", body.get("hasMore") if isinstance(body, dict) else None)
by_bu = collections.Counter(i.get("ProcurementBU") for i in items)
print("by BU", dict(by_bu))
us = [i for i in items if i.get("ProcurementBU") == "Supremo US Business Unit"]
print("Supremo US count", len(us))
for r in items[:0]:
    pass
for r in us[:15]:
    print("  ", r.get("Item"), r.get("ItemId"), r.get("Supplier"), r.get("SupplierId"), r.get("SupplierSite"), r.get("SupplierSiteId"))

st, body = call("/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", {"onlyData": "true", "limit": "5", "q": "OrganizationCode='400'"})
print("ONHAND org400", st, json.dumps(body, ensure_ascii=False)[:600] if isinstance(body, dict) else body)

st, body = call("/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", {"onlyData": "true", "limit": "5", "q": "OrganizationCode='510'"})
print("ONHAND org510", st, json.dumps(body, ensure_ascii=False)[:600] if isinstance(body, dict) else body)

st, body = call("/fscmRestApi/resources/11.13.18.05/inventoryOrganizations", {"onlyData": "true", "limit": "50", "q": "OrganizationCode='400' OR OrganizationCode='500' OR OrganizationCode='510'"})
print("ORGS", st, json.dumps(body, ensure_ascii=False)[:900] if isinstance(body, dict) else body)
