"""Fusion REST の失敗理由（gzip エラー本文）を確認し、最小パラメータで再試行する。"""
import gzip
import json
import sys
import urllib.parse
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "core" / "auth" / "fusion-oauth-authentication" / "scripts"))
import fusion_auth  # noqa: E402

props = fusion_auth.read_properties(REPO_ROOT / "core" / "auth" / "fusionEnv.properties")
token = fusion_auth.get_access_token(props)
base = props["restBaseUrl"].rstrip("/")


def get(path, params=None):
    url = base + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    try:
        return fusion_auth.http_json(
            url,
            headers={"Authorization": f"Bearer {token}"},
            rest_props=props,
            access_token=token,
        )
    except fusion_auth.FusionHttpError as exc:
        body = exc.args[2] if len(exc.args) > 2 else ""
        raw = body.encode("utf-8", errors="ignore") if isinstance(body, str) else body
        try:
            raw = gzip.decompress(raw)
        except Exception:  # noqa: BLE001
            pass
        return {"__error__": exc.args[0], "body": raw.decode("utf-8", errors="replace")[:1000]}


tests = [
    ("itemsV2 minimal", "/fscmRestApi/resources/latest/itemsV2", {"limit": "3", "onlyData": "true"}),
    ("itemsV2 fields", "/fscmRestApi/resources/latest/itemsV2", {"limit": "3", "onlyData": "true", "fields": "ItemId,ItemNumber,ItemDescription,PrimaryUOMValue,OrganizationCode"}),
    ("inventoryOrganizations minimal", "/fscmRestApi/resources/latest/inventoryOrganizations", {"limit": "5"}),
    ("accounts minimal", "/crmRestApi/resources/latest/accounts", {"limit": "5", "onlyData": "true"}),
    ("accounts q", "/crmRestApi/resources/latest/accounts", {"q": "OrganizationName LIKE '%Test%'", "limit": "5", "onlyData": "true", "links": "self"}),
]

for name, path, params in tests:
    res = get(path, params)
    print("=" * 20, name, "=" * 20)
    if "__error__" in res:
        print("HTTP", res["__error__"], res["body"])
    else:
        items = res.get("items", [])
        print("count", len(items), "keys", list(res.keys()))
        for row in items[:3]:
            print(json.dumps(row, ensure_ascii=False)[:600])
