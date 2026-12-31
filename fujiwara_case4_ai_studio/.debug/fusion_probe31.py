"""候補品目（FIT2000/FIT2300/FIT2100/FIT2200）の在庫と説明を確認する読み取り専用プローブ。"""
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
by = {}
for r in rows:
    by.setdefault(r.get("ItemNumber"), []).append((r.get("OrganizationCode"), r.get("OnhandQuantity"), r.get("AvailableToTransact"), r.get("PrimaryUnitOfMeasure")))
for k in ("FIT1000", "FIT1100", "FIT2000", "FIT2100", "FIT2200", "FIT2300", "FIT2500", "FIT3000", "FIT3205"):
    print(k, by.get(k))
print("distinct", sorted(by.keys()))
