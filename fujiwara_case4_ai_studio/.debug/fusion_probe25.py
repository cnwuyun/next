"""ASL の絞り込みクエリと行項目を確認する読み取り専用プローブ。"""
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


ASL = "/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries"
st, body = call(ASL, {"onlyData": "true", "limit": "5"})
if isinstance(body, dict) and body.get("items"):
    r = body["items"][0]
    print("ROW KEYS", sorted(r.keys()))
    print("SAMPLE", json.dumps(r, ensure_ascii=False)[:900])
for tag, q in [
    ("Item = FIT2000", "Item = 'FIT2000'"),
    ("Item LIKE FIT%", "Item LIKE 'FIT%'"),
    ("ItemId single", "ItemId = 300000180065744"),
]:
    st, body = call(ASL, {"q": q, "onlyData": "true", "limit": "50"})
    if isinstance(body, dict):
        print(tag, st, "n=", len(body.get("items") or []), "count=", body.get("count"), "first=", json.dumps((body.get("items") or [None])[0], ensure_ascii=False)[:260])
    else:
        print(tag, st, str(body)[:200])
