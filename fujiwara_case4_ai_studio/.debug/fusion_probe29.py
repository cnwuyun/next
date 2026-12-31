"""itemQuantitySummaries の FIT2000/FIT3205 行と項目を確認する読み取り専用プローブ。"""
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
    return json.loads(raw)


b = get("/fscmRestApi/resources/11.13.18.05/itemQuantitySummaries", {"q": "ItemNumber LIKE 'FIT%'", "limit": "50", "onlyData": "true"})
rows = b.get("items", [])
print("n", len(rows), "count", b.get("count"))
for r in rows:
    if r.get("ItemNumber") in ("FIT2000", "FIT3205"):
        print(r.get("ItemNumber"), r.get("OrganizationCode"), json.dumps(r, ensure_ascii=False)[:800])
print("has FIT3205?", any(r.get("ItemNumber") == "FIT3205" for r in rows))
