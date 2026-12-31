"""販売注文/購買申請/在庫/仕入先/得意先の実データ可否を確認する読み取り専用プローブ。"""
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


def call(method, path, params=None, body=None, timeout=60):
    url = base + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = None
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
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
        return status, text[:800]


def first_item_id():
    st, body = call("GET", "/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "Keyword = 'mouse'", "limit": "1", "onlyData": "true"})
    print("ITEM", st, json.dumps(body.get("items", [{}])[0], ensure_ascii=False)[:1500] if isinstance(body, dict) else body)
    if isinstance(body, dict) and body.get("items"):
        return body["items"][0].get("ItemId")
    return None


item_id = first_item_id()

st, body = call("GET", "/fscmRestApi/resources/11.13.18.05/businessUnits", {"onlyData": "true", "limit": "15", "fields": "BusinessUnitId,BusinessUnitName,BusinessUnitCode"})
print("BUs", st, json.dumps(body, ensure_ascii=False)[:900] if isinstance(body, dict) else body)

st, body = call("GET", "/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"limit": "3", "onlyData": "true"})
print("ASL", st, json.dumps(body, ensure_ascii=False)[:1200] if isinstance(body, dict) else body)

st, body = call("GET", "/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", {"q": f"InventoryItemId={item_id}", "limit": "2", "onlyData": "true"})
print("ONHAND", st, json.dumps(body, ensure_ascii=False)[:900] if isinstance(body, dict) else body)

st, body = call("GET", "/crmRestApi/resources/11.13.18.05/accounts", {"q": "OrganizationName LIKE '%astil%'", "limit": "2", "onlyData": "true", "fields": "PartyId,PartyNumber,OrganizationName,AccountNumber"})
print("ACCOUNT", st, json.dumps(body, ensure_ascii=False)[:800] if isinstance(body, dict) else body)

st, body = call(
    "POST",
    "/fscmRestApi/fom/11.13.18.05/salesOrderAiAssist/getOrderableItemsV2",
    body={
        "ItemSearchKeywords": ["mouse"],
        "ItemSearchLimit": 5,
        "GetPricingFlag": "Y",
        "BusinessUnitId": 300000046987012,
        "OrderedQuantity": "1",
        "UOM": "Ea",
        "ParentItems": [],
        "AccountId": "",
    },
)
print("ORDERABLE", st, json.dumps(body, ensure_ascii=False)[:2000] if not isinstance(body, str) else body[:800])
