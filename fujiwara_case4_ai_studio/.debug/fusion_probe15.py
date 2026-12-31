"""在庫・ASL・品目の複数条件クエリ構文を確認する読み取り専用プローブ。"""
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


def brief(b):
    if isinstance(b, dict):
        items = b.get("items") or []
        return f"count={b.get('count')} n={len(items)} first={json.dumps(items[0], ensure_ascii=False)[:260] if items else None}"
    return str(b)[:260]


OH = "/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails"
for tag, q in [
    ("oh ItemId OR", "InventoryItemId=300000180065744 OR InventoryItemId=300000269157176"),
    ("oh ItemNumber", "ItemNumber='FIT2000'"),
    ("oh ItemNumber or", "ItemNumber='FIT2000' OR ItemNumber='FIT3205'"),
    ("oh paren OR", "(InventoryItemId=300000180065744 OR InventoryItemId=300000269157176)"),
    ("oh org+item", "InventoryItemId=300000180065744 AND OrganizationCode='510'"),
]:
    st, body = call(OH, {"q": q, "onlyData": "true", "limit": "50"})
    print(tag, st, brief(body), flush=True)

ASL = "/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries"
for tag, q in [
    ("asl ItemNumber", "ItemNumber='FIT2000'"),
    ("asl all approved", "Status='Approved'"),
    ("asl none", None),
]:
    params = {"onlyData": "true", "limit": "200"}
    if q:
        params["q"] = q
    st, body = call(ASL, params)
    print(tag, st, brief(body), flush=True)

st, body = call("/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "Keyword = 'fitness'", "onlyData": "true", "limit": "50", "fields": "ItemId,ItemNumber,ItemDescription,PrimaryUOMValue,OrganizationCode,ItemClass"})
rows = body.get("items", []) if isinstance(body, dict) else []
seen = {}
for r in rows:
    seen.setdefault((r.get("ItemId"), r.get("ItemNumber"), r.get("ItemDescription"), r.get("PrimaryUOMValue"), r.get("ItemClass")), 0)
print("KEYWORD fitness items", st, len(rows), flush=True)
for k in seen:
    print("  ", k, flush=True)
