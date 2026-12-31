"""Supremo US の ASL 品目と在庫の有無を確認する読み取り専用プローブ。"""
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


st, body = call("/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"onlyData": "true", "limit": "500", "q": "ProcurementBU='Supremo US Business Unit' and Status='Approved'"})
items = body.get("items", []) if isinstance(body, dict) else []
print("Supremo ASL", st, len(items))
ids = sorted({i.get("ItemId") for i in items if i.get("ItemId")})
print("ids", ids[:30])
if ids:
    st, body = call("/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", {"onlyData": "true", "limit": "100", "q": "InventoryItemId in (" + ",".join(str(x) for x in ids) + ")"})
    print("ONHAND in", st, json.dumps(body, ensure_ascii=False)[:800] if isinstance(body, dict) else body)
for iid in (300000269157176, 300000180065744):
    st, body = call("/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", {"onlyData": "true", "limit": "5", "q": f"InventoryItemId={iid}"})
    print("ONHAND fit", iid, st, json.dumps(body, ensure_ascii=False)[:500] if isinstance(body, dict) else body)
