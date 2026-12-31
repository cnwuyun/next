"""Laura Petrova の上司情報と、承認済み購買申請の実例・購買ルールを確認する読み取り専用プローブ。"""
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
st, body = call(f"/hcmRestApi/resources/latest/publicWorkers/{PID}", {"onlyData": "true", "expand": "assignments"})
a = (body.get("assignments") or [{}])[0] if isinstance(body, dict) else {}
print("ASSIGNMENT keys/values:")
for k in sorted(a.keys()):
    v = a[k]
    if isinstance(v, (str, int, float, bool)) or v is None:
        print("  ", k, "=", v)

# approved PR examples
st, body = call("/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"q": "DocumentStatus='Approved'", "limit": "5", "orderBy": "CreationDate:desc", "onlyData": "true"})
if isinstance(body, dict):
    its = body.get("items") or []
    print("APPROVED PR", st, "n", len(its), "count", body.get("count"))
    for h in its[:5]:
        keys = ("Requisition", "RequisitionHeaderId", "DocumentStatus", "Preparer", "PreparerId", "ApprovedById", "ApprovedByEmail", "ApprovedDate", "LastUpdatedBy", "OverridingApprover", "OverridingApproverId")
        print("  ", {k: h.get(k) for k in keys if k in h})
else:
    print("APPROVED PR", st, str(body)[:200])

# any PR with ApprovedById not null
st, body = call("/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"q": "ApprovedById IS NOT NULL", "limit": "5", "onlyData": "true"})
if isinstance(body, dict):
    its = body.get("items") or []
    print("APPROVED_BY NOT NULL", st, "n", len(its), "count", body.get("count"))
    for h in its[:5]:
        keys = ("Requisition", "DocumentStatus", "Preparer", "ApprovedById", "ApprovedByEmail", "ApprovedDate", "PreparerId")
        print("  ", {k: h.get(k) for k in keys if k in h})
else:
    print("APPROVED_BY NOT NULL", st, str(body)[:200])

# approval rules with ParticipantId as query filter variants (maybe preparer's manager)
for label, pid in [("laura", PID)]:
    for qv in [f"ParticipantId={pid}", f"ParticipantId='{pid}'", f"ParticipantId={pid};DocumentType='Requisition'"]:
        st, body = call("/fscmRestApi/resources/11.13.18.05/approvalRules", {"q": qv, "limit": "5", "onlyData": "true"})
        if isinstance(body, dict):
            print("RULES", qv, st, "n", len(body.get("items") or []), "count", body.get("count"))
            for r in (body.get("items") or [])[:2]:
                print("   ", json.dumps(r, ensure_ascii=False)[:500])
        else:
            print("RULES", qv, st, str(body)[:160])
