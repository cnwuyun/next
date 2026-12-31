"""Fusion REST の生レスポンス（gzip 含む）を確認する読み取り専用プローブ。"""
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


def get(path, params=None, timeout=60):
    url = base + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        status = exc.code
    else:
        status = resp.status
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    text = raw.decode("utf-8", errors="replace")
    try:
        return status, json.loads(text)
    except Exception:  # noqa: BLE001
        return status, text[:1200]


tests = [
    ("itemsV2 11.13", "/fscmRestApi/resources/11.13.18.05/itemsV2", {"limit": "3", "onlyData": "true"}),
    ("itemsV2 latest", "/fscmRestApi/resources/latest/itemsV2", {"limit": "3", "onlyData": "true"}),
    ("itemsV2 q", "/fscmRestApi/resources/11.13.18.05/itemsV2", {"q": "ItemNumber like '%'", "limit": "3", "onlyData": "true"}),
    ("inventoryOrganizations", "/fscmRestApi/resources/11.13.18.05/inventoryOrganizations", {"limit": "5", "onlyData": "true"}),
    ("accounts", "/crmRestApi/resources/11.13.18.05/accounts", {"limit": "5", "onlyData": "true"}),
]

for name, path, params in tests:
    status, body = get(path, params)
    print("=" * 20, name, "HTTP", status, "=" * 20)
    if isinstance(body, dict):
        items = body.get("items")
        if items is not None:
            print("count", len(items), list(body.keys()))
            for row in items[:3]:
                print(json.dumps(row, ensure_ascii=False)[:800])
        else:
            print(json.dumps(body, ensure_ascii=False)[:1200])
    else:
        print(str(body)[:1200])
