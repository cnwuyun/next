"""itemsV2 の FIT% 検索の並び順と件数を確認する読み取り専用プローブ。"""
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
        return status, text[:400]


ITEMS = "/fscmRestApi/resources/11.13.18.05/itemsV2"
st, body = call(ITEMS, {"q": "ItemNumber LIKE 'FIT%'", "limit": "200", "totalResults": "true"})
items = body.get("items", []) if isinstance(body, dict) else []
print("status", st, "n", len(items), "count", body.get("count") if isinstance(body, dict) else "")
seen = []
for i, r in enumerate(items):
    key = (r.get("ItemNumber"), r.get("OrganizationCode"))
    if r.get("ItemNumber") not in [s[0] for s in seen]:
        seen.append((r.get("ItemNumber"), i))
print("first occurrence order:", seen)
