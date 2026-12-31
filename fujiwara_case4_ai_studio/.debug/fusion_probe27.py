"""itemsV2 の AND 条件バリエーションと OR 結果行を確認する読み取り専用プローブ。"""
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
        return 0, f"ERR {exc}", 0
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    text = raw.decode("utf-8", errors="replace")
    try:
        return status, json.loads(text), len(text)
    except Exception:  # noqa: BLE001
        return status, text[:400], len(text)


ITEMS = "/fscmRestApi/resources/11.13.18.05/itemsV2"
for tag, q in [
    ("and lower", "ItemNumber = 'FIT2000' and OrganizationCode = '510'"),
    ("AND orgid", "ItemNumber = 'FIT2000' AND OrganizationId = 300000178584248"),
    ("AND orgcode 510", "ItemNumber = 'FIT2000' AND OrganizationCode = '510'"),
    ("order rev", "OrganizationCode = '510' AND ItemNumber = 'FIT2000'"),
    ("OR rows", "ItemNumber = 'FIT3205' OR ItemNumber = 'FIT2000'"),
]:
    st, body, n = call(ITEMS, {"q": q, "limit": "100", "totalResults": "true"})
    if isinstance(body, dict):
        items = body.get("items") or []
        print(tag, st, "chars", n, "n", len(items), "count", body.get("count"), [(r.get("ItemNumber"), r.get("OrganizationCode"), r.get("ItemId")) for r in items[:5]], flush=True)
    else:
        print(tag, st, "chars", n, str(body)[:200], flush=True)
