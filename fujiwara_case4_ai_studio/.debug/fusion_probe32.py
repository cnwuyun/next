"""FIT2300/FIT2000 の品目マスタ情報を確認する読み取り専用プローブ。"""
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


for num in ("FIT2300", "FIT2000"):
    b = get("/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "ItemNumber = '" + num + "'", "onlyData": "true", "limit": "2"})
    for r in (b.get("items") or [])[:2]:
        print(num, r.get("ItemId"), r.get("ItemDescription"), r.get("PrimaryUOMValue"), r.get("ListPrice"), r.get("OrganizationCode"))
