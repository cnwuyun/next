"""Sykes Gym の既存受注から取引先担当・取引タイプ等を確認する読み取り専用プローブ。"""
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


for path in ("/fscmRestApi/resources/11.13.18.05/salesOrdersForOrderHub", "/fscmRestApi/resources/11.13.18.05/omSalesOrders"):
    st, body = call(path, {"q": "BuyingPartyId=100000471905962", "onlyData": "true", "limit": "2", "expand": "lines"})
    print("===", path, st)
    if isinstance(body, dict):
        for h in (body.get("items") or [])[:2]:
            keys = [k for k in h if k in ("OrderKey", "OrderNumber", "SourceTransactionNumber", "TransactionTypeCode", "StatusCode", "RequestedShipDate", "RequestedDate", "PaymentTermsCode", "BuyingPartyContactId", "PreferredSoldToContactPointId", "AgentCode", "BusinessUnitId", "TransactionalCurrencyCode", "PricingStrategyId")]
            tips = {k: h.get(k) for k in ("shipToCustomer", "billToCustomer") if k in h}
            print(" HDR", {k: h.get(k) for k in keys}, tips)
            for ln in (h.get("lines") or [])[:2]:
                print("  LINE", {k: ln.get(k) for k in ("LineNumber", "ProductNumber", "ItemNumber", "OrderedQuantity", "OrderedUOMCode", "UnitListPrice", "UnitSellingPrice", "LineTypeCode") if k in ln})
    else:
        print(str(body)[:300])
