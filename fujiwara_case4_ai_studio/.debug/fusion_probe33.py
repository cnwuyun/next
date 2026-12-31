"""作成済み購買申請（381718 など）の参照可否を確認する読み取り専用プローブ。"""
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


st, body = call("/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"q": "RequisitionHeaderId=300000343980407", "onlyData": "true", "limit": "1", "expand": "lines"})
if isinstance(body, dict):
    its = body.get("items") or []
    print("PR 381718 GET status", st, "n", len(its))
    for h in its:
        print({k: h.get(k) for k in ("Requisition", "RequisitionHeaderId", "DocumentStatus", "Preparer", "PreparerEmail", "RequisitioningBU", "CurrencyCode", "ExternallyManagedFlag") if k in h})
        for ln in (h.get("lines") or [])[:2]:
            print("  LINE", {k: ln.get(k) for k in ("LineNumber", "Item", "ItemDescription", "Quantity", "Price", "CurrencyCode", "SupplierId", "DestinationOrganizationId") if k in ln})
else:
    print("PR GET", st, str(body)[:300])

# 直近の購買申請一覧（参照権限の確認）
st, body = call("/fscmRestApi/resources/11.13.18.05/purchaseRequisitions", {"onlyData": "true", "limit": "5", "orderBy": "CreationDate:desc"})
if isinstance(body, dict):
    print("RECENT", st, [(h.get("Requisition"), h.get("Preparer"), h.get("RequisitioningBU"), h.get("DocumentStatus")) for h in (body.get("items") or [])])
else:
    print("RECENT", st, str(body)[:200])
