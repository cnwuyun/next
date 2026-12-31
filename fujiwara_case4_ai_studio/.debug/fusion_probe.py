"""Fusion 環境の実データ（品目・在庫・仕入先・得意先・組織）を読み取り専用で確認する。"""
import json
import sys
import urllib.parse
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "core" / "auth" / "fusion-oauth-authentication" / "scripts"))
import fusion_auth  # noqa: E402

props = fusion_auth.read_properties(REPO_ROOT / "core" / "auth" / "fusionEnv.properties")
token = fusion_auth.get_access_token(props)
base = props["restBaseUrl"].rstrip("/")


def get(path, params=None):
    url = base + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    return fusion_auth.http_json(
        url,
        headers={"Authorization": f"Bearer {token}"},
        rest_props=props,
        access_token=token,
    )


def show(title, obj, limit=4000):
    print("=" * 20, title, "=" * 20)
    text = json.dumps(obj, ensure_ascii=False, indent=1)
    print(text[:limit])


queries = {
    "inventoryOrganizations": (
        "/fscmRestApi/resources/latest/inventoryOrganizations",
        {
            "onlyData": "true",
            "limit": "50",
            "fields": "OrganizationId,OrganizationCode,OrganizationName,InventoryFlag,MasterOrganizationId,BusinessUnitName",
        },
    ),
    "itemsV2": (
        "/fscmRestApi/resources/latest/itemsV2",
        {
            "onlyData": "true",
            "limit": "60",
            "orderBy": "ItemNumber",
            "fields": "ItemId,ItemNumber,ItemDescription,PrimaryUOMValue,OrganizationCode,OrganizationId,LifecyclePhaseValue,UserItemTypeValue,ItemClass",
        },
    ),
    "onhandQuantityDetails": (
        "/fscmRestApi/resources/latest/onhandQuantityDetails",
        {"onlyData": "true", "limit": "60"},
    ),
    "suppliers": (
        "/fscmRestApi/resources/latest/suppliers",
        {"onlyData": "true", "limit": "40", "fields": "SupplierId,SupplierNumber,Supplier,Status,SupplierType"},
    ),
    "accounts": (
        "/crmRestApi/resources/latest/accounts",
        {
            "onlyData": "true",
            "limit": "40",
            "fields": "PartyId,PartyNumber,OrganizationName,AccountNumber",
        },
    ),
    "purchaseRequisitions": (
        "/fscmRestApi/resources/latest/purchaseRequisitions",
        {"onlyData": "true", "limit": "3"},
    ),
    "salesOrders": (
        "/fscmRestApi/resources/latest/salesOrdersForOrderHub",
        {"onlyData": "true", "limit": "2"},
    ),
}

for name, (path, params) in queries.items():
    try:
        result = get(path, params)
        items = result.get("items")
        if items is not None:
            print("=" * 20, name, f"count={len(items)}", "hasMore=", result.get("hasMore"), "=" * 20)
            for row in items:
                print(json.dumps(row, ensure_ascii=False))
        else:
            show(name, result)
    except Exception as exc:  # noqa: BLE001
        print("=" * 20, name, "ERROR", "=" * 20)
        print(str(exc)[:800])
