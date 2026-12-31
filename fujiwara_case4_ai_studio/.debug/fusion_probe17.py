"""itemQuantitySummaries の挙動を確認する読み取り専用プローブ。"""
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


path = "/fscmRestApi/resources/11.13.18.05/itemQuantitySummaries"
for tag, params in [
    ("all", {"onlyData": "true", "limit": "200"}),
    ("q inv id", {"onlyData": "true", "limit": "200", "q": "InventoryItemId=300000180065744"}),
    ("q itemnumber or", {"onlyData": "true", "limit": "200", "q": "ItemNumber='FIT2000' OR ItemNumber='FIT3205'"}),
    ("q itemnumber in", {"onlyData": "true", "limit": "200", "q": "ItemNumber in ('FIT2000','FIT3205')"}),
]:
    st, body = call(path, params)
    if isinstance(body, dict):
        items = body.get("items") or []
        print(tag, st, "count", body.get("count"), "n", len(items), "hasMore", body.get("hasMore"), flush=True)
        for r in items[:5]:
            print("   ", json.dumps(r, ensure_ascii=False)[:700], flush=True)
    else:
        print(tag, st, body, flush=True)
