"""クエリ構文と ASL 品目の在庫・品目詳細を確認する読み取り専用プローブ。"""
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
        return status, text[:600]


def brief(b):
    if isinstance(b, dict):
        return f"count={b.get('count')} items={len(b.get('items') or [])} first={json.dumps((b.get('items') or [None])[0], ensure_ascii=False)[:300]}"
    return str(b)[:300]


for tag, path, params in [
    ("items ItemId in", "/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "ItemId in (300000180065744,300000269157176)", "onlyData": "true", "limit": "10"}),
    ("items LIKE", "/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "ItemDescription LIKE '%Fitness%'", "onlyData": "true", "limit": "10"}),
    ("items Keyword", "/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "Keyword = 'treadmill'", "onlyData": "true", "limit": "10"}),
    ("ASL ItemId in", "/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"q": "ItemId in (300000180065744)", "onlyData": "true", "limit": "10"}),
    ("ASL OR", "/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"q": "ItemId=300000180065744 OR ItemId=300000269157176", "onlyData": "true", "limit": "10"}),
]:
    st, body = call(path, params)
    print(tag, st, brief(body), flush=True)

st, body = call("/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"onlyData": "true", "limit": "500"})
rows = [i for i in body.get("items", []) if i.get("ProcurementBU") == "Supremo US Business Unit"]
ids = sorted({i.get("ItemId") for i in rows if i.get("ItemId")})
nums = sorted({i.get("Item") for i in rows if i.get("Item")})
print("Supremo US ASL rows", len(rows), "ids", len(ids), flush=True)
print("item numbers", nums, flush=True)
st, ob = call("/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", {"q": "InventoryItemId in (" + ",".join(str(x) for x in ids) + ")", "onlyData": "true", "limit": "200"})
oh = ob.get("items", []) if isinstance(ob, dict) else []
print("ONHAND for ASL ids", st, "rows", len(oh), flush=True)
by_item = {}
for r in oh:
    by_item.setdefault(r.get("InventoryItemId"), []).append((r.get("OrganizationCode"), r.get("OnhandQuantity"), r.get("ReservedQuantity")))
for iid, vals in by_item.items():
    print("  onhand", iid, vals, flush=True)
st, ib = call("/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "ItemNumber = " + " OR ItemNumber = ".join("'" + n + "'" for n in nums[:20]), "onlyData": "true", "limit": "100", "fields": "ItemId,ItemNumber,ItemDescription,PrimaryUOMValue,OrganizationCode,ItemClass"})
seen = {}
for r in (ib.get("items", []) if isinstance(ib, dict) else []):
    seen.setdefault((r.get("ItemId"), r.get("ItemNumber")), (r.get("ItemDescription"), r.get("PrimaryUOMValue"), r.get("ItemClass")))
print("ITEM DETAILS", len(seen), flush=True)
for (iid, num), v in seen.items():
    print("  ", iid, num, v, "ONHAND" if iid in by_item else "", flush=True)
