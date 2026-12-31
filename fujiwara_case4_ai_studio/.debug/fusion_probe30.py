"""itemsV2 の複数品目 OR 条件（括弧・別記法）を確認する読み取り専用プローブ。"""
import gzip
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "core" / "auth" / "fusion-oauth-authentication" / "scripts"))
import fusion_auth  # noqa: E402

props = fusion_auth.read_properties(REPO_ROOT / "core" / "auth" / "fusionEnv.properties")
token = str(fusion_auth.get_access_token(props))
base = props["restBaseUrl"].rstrip("/")


def get(path, params):
    u = base + path + "?" + urllib.parse.urlencode(params)
    r = urllib.request.Request(u, headers={"Authorization": "Bearer " + token, "Accept": "application/json"})
    raw = urllib.request.urlopen(r, timeout=60).read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    text = raw.decode("utf-8", errors="replace")
    return json.loads(text), len(text)


for tag, q in [
    ("paren OR", "(ItemNumber = 'FIT3205' OR ItemNumber = 'FIT2000')"),
    ("reverse OR", "ItemNumber = 'FIT2000' OR ItemNumber = 'FIT3205'"),
    ("comma in", "ItemNumber in ('FIT3205','FIT2000')"),
    ("single 2000", "ItemNumber = 'FIT2000'"),
    ("single 3205", "ItemNumber = 'FIT3205'"),
]:
    try:
        b, n = get("/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": q, "limit": "100", "onlyData": "true"})
        items = b.get("items", [])
        print(tag, "chars", n, "n", len(items), "count", b.get("count"), [(r.get("ItemNumber"), r.get("OrganizationCode")) for r in items[:8]], flush=True)
    except Exception as e:
        print(tag, "ERR", str(e)[:160], flush=True)
