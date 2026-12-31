"""品目・在庫の実データ構造を確認する読み取り専用プローブ。"""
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


def get(path, params=None, timeout=90):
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
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    text = raw.decode("utf-8", errors="replace")
    try:
        return status, json.loads(text)
    except Exception:  # noqa: BLE001
        return status, text[:1500]


queries = [
    ("items keyword cable", "/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "ItemDescription like '%cable%'", "limit": "10", "onlyData": "true"}),
    ("items keyword a", "/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "ItemNumber like 'A%'", "limit": "10", "onlyData": "true"}),
    ("items Keyword param", "/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "Keyword = 'cable'", "limit": "10", "onlyData": "true"}),
]

first_item_id = None
for name, path, params in queries:
    status, body = get(path, params)
    print("=" * 20, name, "HTTP", status, "=" * 20)
    if isinstance(body, dict) and isinstance(body.get("items"), list):
        print("count", len(body["items"]), "hasMore", body.get("hasMore"))
        for row in body["items"][:10]:
            keys = [k for k in ("ItemId", "ItemNumber", "ItemDescription", "PrimaryUOMValue", "OrganizationCode", "OrganizationId", "LifecyclePhaseValue", "ItemClass", "UserItemTypeValue") if k in row]
            print(json.dumps({k: row[k] for k in keys}, ensure_ascii=False))
            if first_item_id is None and row.get("ItemId"):
                first_item_id = row["ItemId"]
    else:
        print(str(body)[:1000])

if first_item_id:
    p = "/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails"
    status, body = get(p, {"q": f"InventoryItemId={first_item_id}", "limit": "10", "onlyData": "true"})
    print("=" * 20, "onhand for", first_item_id, "HTTP", status, "=" * 20)
    print(json.dumps(body, ensure_ascii=False)[:2500])
