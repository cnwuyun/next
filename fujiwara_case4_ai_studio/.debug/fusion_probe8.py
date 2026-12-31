"""FIT 品目の在庫・ASL・検索クエリの挙動を確認する読み取り専用プローブ。"""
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


def item_rows(q, limit="30"):
    st, body = call("/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": q, "limit": limit, "onlyData": "true", "fields": "ItemId,ItemNumber,ItemDescription,PrimaryUOMValue,OrganizationCode,OrganizationId,LifecyclePhaseValue,ItemClass"})
    if isinstance(body, dict) and isinstance(body.get("items"), list):
        print(f"--- items q={q} HTTP {st} count={len(body['items'])} ---")
        seen = {}
        for r in body["items"]:
            key = (r.get("ItemNumber"), r.get("OrganizationCode"))
            if key in seen:
                continue
            seen[key] = 1
            print("  ", r.get("ItemId"), r.get("ItemNumber"), r.get("ItemDescription")[:50], r.get("PrimaryUOMValue"), r.get("OrganizationCode"), r.get("ItemClass"))
        return body["items"]
    print("--- items q=", q, "HTTP", st, str(body)[:300])
    return []


item_rows("ItemNumber = 'FIT3205' OR ItemNumber = 'FIT2000'")
rows = item_rows("Keyword = 'fitness'")
item_ids = sorted({r.get("ItemId") for r in rows if r.get("ItemId")})[:6]
print("sample item ids", item_ids)

for iid in item_ids[:4]:
    st, body = call("/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails", {"q": f"InventoryItemId={iid}", "onlyData": "true", "limit": "10"})
    tot = 0
    orgs = []
    if isinstance(body, dict) and isinstance(body.get("items"), list):
        for r in body["items"]:
            tot += r.get("OnhandQuantity") or 0
            orgs.append((r.get("OrganizationCode"), r.get("OnhandQuantity"), r.get("ReservedQuantity")))
    print("ONHAND", iid, st, "total", tot, orgs)

st, body = call("/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"q": "ItemNumber = 'FIT3205'", "onlyData": "true", "limit": "5"})
print("ASL by itemnumber", st, json.dumps(body, ensure_ascii=False)[:600] if isinstance(body, dict) else body)
