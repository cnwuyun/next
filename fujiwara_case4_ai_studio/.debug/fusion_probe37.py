"""Ravi Chandra の情報と承認履歴・承認ルールの取得可否を確認する読み取り専用プローブ。"""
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
        return status, text[:200]


# Ravi Chandra
for q in ["LastName='Chandra'", "DisplayName LIKE '%Ravi Chandra%'"]:
    st, body = call("/hcmRestApi/resources/latest/publicWorkers", {"q": q, "limit": "10", "onlyData": "true"})
    if isinstance(body, dict):
        its = body.get("items") or []
        print("RAVI search", q, st, "n", len(its))
        for w in its[:5]:
            print("   ", {k: w.get(k) for k in ("PersonId", "PersonNumber", "DisplayName", "WorkEmail", "Username", "Title") if k in w})
    else:
        print("RAVI search", q, st, str(body)[:160])

# Ravi assignment
st, body = call("/hcmRestApi/resources/latest/publicWorkers", {"q": "LastName='Chandra'", "limit": "1", "onlyData": "true", "expand": "assignments"})
if isinstance(body, dict) and body.get("items"):
    w = body["items"][0]
    rid = w.get("PersonId")
    print("RAVI personId", rid)
    a = (w.get("assignments") or [{}])[0]
    print("   assignment:", {k: a.get(k) for k in ("AssignmentName", "JobName", "BusinessUnitName", "DepartmentName", "ManagerName", "LocationName") if k in a})
    st, body = call("/fscmRestApi/resources/11.13.18.05/approvalRules", {"q": f"ParticipantId={rid}", "limit": "20", "onlyData": "true"})
    if isinstance(body, dict):
        print("RAVI approvalRules n", len(body.get("items") or []), "count", body.get("count"))
        for r in (body.get("items") or [])[:5]:
            print("   ", json.dumps(r, ensure_ascii=False)[:500])
    else:
        print("RAVI approvalRules", st, str(body)[:160])

# approval history candidate endpoints
pid = "300000343980407"
for path in [
    f"/fscmRestApi/resources/11.13.18.05/purchaseRequisitions/{pid}/child/approvalHistory",
    f"/fscmRestApi/resources/11.13.18.05/purchaseRequisitions/{pid}/child/approvalHistories",
    f"/fscmRestApi/resources/11.13.18.05/purchaseRequisitions/{pid}/child/approvers",
    "/fscmRestApi/resources/11.13.18.05/purchaseRequisitionApprovalHistories",
    "/fscmRestApi/resources/11.13.18.05/poRequisitionApprovalHistory",
]:
    st, body = call(path, {"limit": "5"})
    print("HIST", path.split("/11.13.18.05/")[-1], st, (list(body.keys())[:6] if isinstance(body, dict) else str(body)[:80]))
