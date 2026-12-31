"""購買申請 381718 の承認関連項目と Laura Petrova の組織情報を確認する読み取り専用プローブ。"""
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


# A. PR header full keys & approval related fields
st, body = call("/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"q": "RequisitionHeaderId=300000343980407", "onlyData": "true", "limit": "1"})
if isinstance(body, dict) and body.get("items"):
    h = body["items"][0]
    keys = sorted(h.keys())
    print("PR status", st, "keys", len(keys))
    pat = re.compile(r"approv|next|status|submit|preparer|requester|authoriz|buyer|negotiat", re.I)
    print("PR approval-ish:", {k: h[k] for k in keys if pat.search(k)})
    print("PR createdBy:", h.get("CreatedBy"), "LastUpdatedBy:", h.get("LastUpdatedBy"))

# B. HCM workers search
for path, params in [
    ("/hcmRestApi/resources/latest/workers", {"q": "LastName='Petrova'", "limit": "5", "onlyData": "true"}),
    ("/hcmRestApi/resources/11.13.18.05/workers", {"q": "LastName='Petrova'", "limit": "5", "onlyData": "true"}),
    ("/hcmRestApi/resources/latest/publicWorkers", {"q": "LastName='Petrova'", "limit": "5", "onlyData": "true"}),
]:
    st, body = call(path, params)
    if isinstance(body, dict):
        its = body.get("items") or []
        print("WORKERS", path, st, "n", len(its), "count", body.get("count"))
        for w in its[:3]:
            sc = {k: v for k, v in w.items() if isinstance(v, (str, int, float, bool)) and re.search(r"Name|Number|Id$|Email|Manager|Supervisor|Title|Position|Organi", k, re.I)}
            print("   ", json.dumps(sc, ensure_ascii=False)[:900])
    else:
        print("WORKERS", path, st, str(body)[:160])

# C. requisition approval related resources
for path in [
    "/fscmRestApi/resources/11.13.18.05/purchaseRequisitionApprovals",
    "/fscmRestApi/resources/11.13.18.05/requisitionApprovals",
    "/fscmRestApi/resources/11.13.18.05/poApprovalRules",
    "/fscmRestApi/resources/11.13.18.05/approvalRules",
]:
    st, body = call(path, {"limit": "1"})
    print("RES", path, st, (list(body.keys())[:8] if isinstance(body, dict) else str(body)[:100]))
