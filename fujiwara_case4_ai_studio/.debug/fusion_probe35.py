"""Laura Petrova の上司・組織・購買承認ルールを確認する読み取り専用プローブ。"""
import gzip
import json
import re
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
        return status, text[:300]


PID = "100000471765125"
# 1. public worker detail & nested
for params in [
    {"onlyData": "true", "expand": "assignments"},
    {"onlyData": "true", "expand": "supervisor"},
]:
    st, body = call(f"/hcmRestApi/resources/latest/publicWorkers/{PID}", params)
    if isinstance(body, dict):
        keys = sorted(body.keys())
        print("WORKER detail", st, "keys", len(keys))
        pat = re.compile(r"super|manager|position|organi|assign|business|department|job|location|legal|person", re.I)
        print("  interesting:", json.dumps({k: body[k] for k in keys if pat.search(k) and not isinstance(body[k], (dict, list))}, ensure_ascii=False)[:1200])
        for k in keys:
            if isinstance(body[k], (dict, list)):
                print("  nested", k, json.dumps(body[k], ensure_ascii=False)[:600])
    else:
        print("WORKER detail", st, str(body)[:200])

# 2. approval rules by participant
for path in ["/fscmRestApi/resources/11.13.18.05/approvalRules"]:
    for params in [
        {"q": f"ParticipantId={PID}", "limit": "20", "onlyData": "true"},
        {"ParticipantId": PID, "limit": "20", "onlyData": "true"},
    ]:
        st, body = call(path, params)
        if isinstance(body, dict):
            its = body.get("items") or []
            print("APPROVAL RULES", params, st, "n", len(its), "count", body.get("count"), "keys", list(body.keys())[:8])
            for r in its[:5]:
                print("   rule:", json.dumps(r, ensure_ascii=False)[:900])
        else:
            print("APPROVAL RULES", params, st, str(body)[:200])
