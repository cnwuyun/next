"""itemQuantitySummaries の OR 構文と在庫詳細を確認する読み取り専用プローブ。"""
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
        return status, text[:400]


def brief(body):
    if isinstance(body, dict):
        items = body.get("items") or []
        nums = sorted({(r.get("ItemNumber"), r.get("OrganizationCode"), r.get("OnhandQuantity"), r.get("AvailableToTransact")) for r in items})
        return f"count={body.get('count')} n={len(items)} hasMore={body.get('hasMore')} nums={nums[:20]}"
    return str(body)[:300]


IQS = "/fscmRestApi/resources/11.13.18.05/itemQuantitySummaries"
for tag, q in [
    ("iqs eq OR", "ItemNumber = 'FIT2000' OR ItemNumber = 'FIT3205'"),
    ("iqs LIKE OR", "ItemNumber LIKE 'FIT2000%' OR ItemNumber LIKE 'FIT3205%'"),
    ("iqs eq FIT2000", "ItemNumber = 'FIT2000'"),
    ("iqs eq FIT3205", "ItemNumber = 'FIT3205'"),
    ("iqs LIKE FIT32%", "ItemNumber LIKE 'FIT32%'"),
]:
    st, body = call(IQS, {"q": q, "onlyData": "true", "limit": "200"})
    print(tag, st, brief(body), flush=True)

st, body = call(IQS, {"q": "ItemNumber = 'FIT2000'", "onlyData": "true", "limit": "2"})
if isinstance(body, dict) and body.get("items"):
    print("FULL FIT2000 row fields:", json.dumps(body["items"][0], ensure_ascii=False)[:2500], flush=True)
