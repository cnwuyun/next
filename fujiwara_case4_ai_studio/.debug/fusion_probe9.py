"""FIT 品目の在庫・ASL・得意先の実データを確認する読み取り専用プローブ。"""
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
        return status, text[:500]


st, body = call("/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "Keyword = 'FIT 3205'", "limit": "5", "onlyData": "true", "fields": "ItemId,ItemNumber,ItemDescription,PrimaryUOMValue,OrganizationCode,OrganizationId,LifecyclePhaseValue,ItemClass"})
print("FIT3205", st, json.dumps(body, ensure_ascii=False)[:700] if isinstance(body, dict) else body)

st, body = call("/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "Keyword = 'FIT 2000'", "limit": "5", "onlyData": "true", "fields": "ItemId,ItemNumber,ItemDescription,PrimaryUOMValue,OrganizationCode,OrganizationId,LifecyclePhaseValue,ItemClass"})
print("FIT2000", st, json.dumps(body, ensure_ascii=False)[:700] if isinstance(body, dict) else body)

for iid in (300000269157176,):
    st, body = call("/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", {"q": f"InventoryItemId={iid}", "onlyData": "true", "limit": "20"})
    print("ONHAND", iid, st, json.dumps(body, ensure_ascii=False)[:1200] if isinstance(body, dict) else body)
    st, body = call("/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"q": f"ItemId={iid}", "onlyData": "true", "limit": "5"})
    print("ASL", iid, st, json.dumps(body, ensure_ascii=False)[:900] if isinstance(body, dict) else body)

st, body = call("/crmRestApi/resources/11.13.18.05/accounts", {"q": "OrganizationName LIKE '%sykes%'", "limit": "2", "onlyData": "true"})
if isinstance(body, dict) and body.get("items"):
    for r in body["items"]:
        print("ACCOUNT", {k: r.get(k) for k in ("PartyId", "PartyNumber", "OrganizationName", "SalesProfileNumber", "Type", "SalesProfileStatus") if k in r})
