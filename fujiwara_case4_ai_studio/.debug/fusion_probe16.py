"""在庫全件の取得可否と件数を確認する読み取り専用プローブ。"""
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


OH = "/fscmRestApi/resources/11.13.18.05/onhandQuantityDetails"
for tag, params in [
    ("all limit 5 totalResults", {"onlyData": "true", "limit": "5", "totalResults": "true"}),
    ("all limit 500", {"onlyData": "true", "limit": "500", "totalResults": "true"}),
]:
    st, body = call(OH, params)
    if isinstance(body, dict):
        items = body.get("items") or []
        print(tag, st, "count=", body.get("count"), "n=", len(items), "hasMore=", body.get("hasMore"), flush=True)
        if tag.endswith("500"):
            by = {}
            for r in items:
                k = (r.get("InventoryItemId"), r.get("ItemNumber"))
                by.setdefault(k, []).append((r.get("OrganizationCode"), r.get("OnhandQuantity"), r.get("ReservedQuantity")))
            fit = {k: v for k, v in by.items() if isinstance(k[1], str) and (k[1].startswith("FIT") or k[1].startswith("CM") is False)}
            for k in list(by)[:15]:
                print("  sample", k, by[k], flush=True)
            print("  distinct items", len(by), flush=True)
    else:
        print(tag, st, body, flush=True)
