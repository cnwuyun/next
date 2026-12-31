"""注文・購買申請の実データ形状を確認する読み取り専用プローブ。"""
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


def call(method, path, params=None, body=None, timeout=60):
    url = base + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = None
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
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


def show(tag, st, body, limit=1800):
    print("=" * 8, tag, st, "=" * 8)
    if isinstance(body, dict):
        print(json.dumps(body, ensure_ascii=False)[:limit])
    else:
        print(str(body)[:limit])


st, body = call("GET", "/crmRestApi/resources/11.13.18.05/accounts", {"q": "OrganizationName LIKE '%astil%'", "limit": "1", "onlyData": "true"})
show("ACCOUNT astil", st, body, 2500)

st, body = call("GET", "/fscmRestApi/resources/11.13.18.05/omSalesOrders", {"onlyData": "true", "limit": "1", "orderBy": "CreationDate:desc"})
show("SO header", st, body, 2000)
so = body.get("items", [{}])[0] if isinstance(body, dict) and isinstance(body.get("items"), list) else {}
hid = so.get("HeaderId")
if hid:
    st, body = call("GET", f"/fscmRestApi/resources/11.13.18.05/omSalesOrders/{hid}/child/lines", {"onlyData": "true", "limit": "1"})
    show("SO line", st, body, 2500)
    st, body = call("GET", f"/fscmRestApi/resources/11.13.18.05/omSalesOrders/{hid}/child/billToCustomer", {"onlyData": "true", "limit": "1"})
    show("SO billTo", st, body, 1200)
    st, body = call("GET", f"/fscmRestApi/resources/11.13.18.05/omSalesOrders/{hid}/child/shipToCustomer", {"onlyData": "true", "limit": "1"})
    show("SO shipTo", st, body, 1200)

st, body = call("GET", "/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"q": "ItemId=100000000458328", "onlyData": "true", "limit": "5"})
show("ASL item mouse", st, body, 1600)

st, body = call("GET", "/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"onlyData": "true", "limit": "1", "orderBy": "CreationDate:desc", "expand": "lines"})
show("PR", st, body, 3000)
