"""既存購買申請の構造と作成者・組織情報を確認する読み取り専用プローブ。"""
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
        return status, text[:800]


st, body = call("/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"onlyData": "true", "limit": "5", "orderBy": "CreationDate:desc", "expand": "lines"})
print("PR recent", st)
if isinstance(body, dict):
    for h in body.get("items", []):
        keys = ["RequisitionHeaderId", "Requisition", "PreparerId", "Preparer", "PreparerEmail", "RequisitioningBUId", "RequisitioningBU", "DocumentStatus", "CurrencyCode", "Description", "SourceApplicationCode", "CreationDate"]
        print(" HDR", {k: h.get(k) for k in keys if k in h})
        for ln in (h.get("lines") or [])[:2]:
            print("  LINE", json.dumps(ln, ensure_ascii=False)[:1800])

for q in ("RequisitioningBUId=300000180010546", "RequisitioningBU='Supremo US Business Unit'"):
    st, body = call("/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"onlyData": "true", "limit": "3", "q": q})
    print("PR BU query", q, st, json.dumps(body, ensure_ascii=False)[:800] if isinstance(body, dict) else body)

st, body = call("/fscmRestApi/resources/11.13.18.05/requisitioningBusinessUnits", {"onlyData": "true", "limit": "20"})
print("REQ BU", st, json.dumps(body, ensure_ascii=False)[:1500] if isinstance(body, dict) else body)

st, body = call("/fscmRestApi/resources/11.13.18.05/inventoryOrganizations", {"onlyData": "true", "limit": "20", "q": "OrganizationCode='510' OR OrganizationCode='001' OR OrganizationCode='002'"})
print("ORGS", st, json.dumps(body, ensure_ascii=False)[:1200] if isinstance(body, dict) else body)
