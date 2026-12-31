"""Supremo US ASL 品目の詳細・在庫を確認する読み取り専用プローブ。"""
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


st, body = call("/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"onlyData": "true", "limit": "500"})
rows = [i for i in body.get("items", []) if i.get("ProcurementBU") == "Supremo US Business Unit"]
ids = sorted({i.get("ItemId") for i in rows if i.get("ItemId")})
print("Supremo US ASL rows", len(rows), "items", len(ids))

items_by_id = {}
for iid in ids:
    st, b = call("/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": f"ItemId = {iid}", "limit": "1", "onlyData": "true"})
    if isinstance(b, dict) and b.get("items"):
        it = b["items"][0]
        items_by_id[iid] = it
        st2, ob = call("/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", {"q": f"InventoryItemId={iid}", "onlyData": "true", "limit": "50"})
        oh = ob.get("items", []) if isinstance(ob, dict) else []
        total = sum(float(x.get("OnhandQuantity") or 0) for x in oh)
        orgs = sorted({x.get("OrganizationCode") for x in oh})
        sup = sorted({(r.get("Supplier"), r.get("SupplierSite"), r.get("ProcurementBU")) for r in rows if r.get("ItemId") == iid})
        print(iid, it.get("ItemNumber"), "|", it.get("ItemDescription"), "| UOM", it.get("PrimaryUOMValue"), "| onhand", total, orgs, "| ASL", sup)
