"""複数品目の在庫クエリと LIKE 構文を確認する読み取り専用プローブ。"""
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


def brief(body):
    if isinstance(body, dict):
        items = body.get("items") or []
        nums = sorted({(r.get("ItemNumber"), r.get("OrganizationCode"), r.get("OnhandQuantity"), r.get("AvailableToTransact")) for r in items})
        return f"count={body.get('count')} n={len(items)} hasMore={body.get('hasMore')} nums={nums[:12]}"
    return str(body)[:300]


for path, tag, q in [
    ("/fscmRestApi/resources/11.13.18.05/itemQuantitySummaries", "iqs OR invids", "InventoryItemId=300000180065744 OR InventoryItemId=300000269157176"),
    ("/fscmRestApi/resources/11.13.18.05/itemQuantitySummaries", "iqs LIKE FIT%", "ItemNumber LIKE 'FIT%'"),
    ("/fscmRestApi/resources/11.13.18.05/itemQuantitySummaries", "iqs LIKE FIT3%", "ItemNumber LIKE 'FIT3%'"),
    ("/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", "oh LIKE FIT%", "ItemNumber LIKE 'FIT%'"),
    ("/fscmRestApi/resources/11.13.18.05/itemsV2", "items LIKE FIT%", "ItemNumber LIKE 'FIT%'"),
]:
    st, body = call(path, {"q": q, "onlyData": "true", "limit": "200"})
    print(tag, st, brief(body), flush=True)
