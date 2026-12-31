"""既存販売注文の構造と ASL 実データを確認する読み取り専用プローブ。"""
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


def call(method, path, params=None, timeout=60):
    url = base + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"}, method=method)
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


st, body = call("GET", "/fscmRestApi/resources/11.13.18.05/omSalesOrders", {"onlyData": "true", "limit": "1", "orderBy": "HeaderId:desc"})
print("SO HEADER", st)
if isinstance(body, dict) and body.get("items"):
    h = body["items"][0]
    keys = ["HeaderId", "OrderNumber", "BusinessUnitId", "BusinessUnitName", "BuyingPartyId", "BuyingPartyName", "TransactionalCurrencyCode", "RequestedDate", "PaymentTermsCode", "SubmittedFlag", "SourceTransactionSystem"]
    print(json.dumps({k: h.get(k) for k in keys if k in h}, ensure_ascii=False))
    hid = h["HeaderId"]
    for child in ("lines", "billToCustomer", "shipToCustomer"):
        st2, b2 = call("GET", f"/fscmRestApi/resources/11.13.18.05/omSalesOrders/{hid}/child/{child}", {"onlyData": "true", "limit": "1"})
        print(" SO", child, st2, json.dumps(b2, ensure_ascii=False)[:1500] if not isinstance(b2, str) else b2[:500])

st, body = call("GET", "/fscmRestApi/resources/11.13.18.05/procurementApprovedSupplierListEntries", {"onlyData": "true", "limit": "20", "q": "Status='Approved'"})
print("ASL", st)
if isinstance(body, dict) and body.get("items"):
    for row in body["items"][:20]:
        print("  ASL", row.get("ItemId"), row.get("Item"), row.get("Supplier"), row.get("SupplierId"), row.get("ProcurementBU"), row.get("Status"))
