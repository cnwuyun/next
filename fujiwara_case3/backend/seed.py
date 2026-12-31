"""デモ用フィクションデータの投入.

顧客・仕入先はすべて架空。実在企業との取引を示すものではない。
"""
from __future__ import annotations

from datetime import date

from sqlalchemy.orm import Session

from .models import (
    AppSetting,
    Customer,
    ForecastNotice,
    Inventory,
    Product,
    PurchaseRequest,
    SalesOrder,
    SalesPlan,
    Supplier,
)
from .config import APPROVAL_THRESHOLD

CUSTOMERS = [
    ("C001", "東都モビリティ株式会社", "車載機器", "購買部 佐伯", 300_000_000),
    ("C002", "ミナト電機株式会社", "産業機器", "調達課 三浦", 200_000_000),
    ("C003", "北斗テクノロジーズ株式会社", "通信機器", "購買部 大西", 150_000_000),
    ("C004", "セイワ電子工業株式会社", "家電", "資材部 岡田", 120_000_000),
    ("C005", "フロンティアロボティクス株式会社", "ロボット", "購買課 村山", 180_000_000),
    ("C006", "光和ソリューションズ株式会社", "EMS", "調達部 石川", 250_000_000),
    ("C007", "ネオステラデバイス株式会社", "医療機器", "購買部 西野", 90_000_000),
    ("C008", "アオバインダストリー株式会社", "FA機器", "調達課 藤井", 110_000_000),
]

SUPPLIERS = [
    ("S001", "アジアンセミコンダクター社", "台湾", 45, "月末締め 60日"),
    ("S002", "グローバルウェハ社", "米国", 60, "月末締め 45日"),
    ("S003", "ユーロシリコン社", "ドイツ", 55, "月末締め 60日"),
    ("S004", "サクラ電子部品株式会社", "日本", 20, "月末締め 30日"),
    ("S005", "パシフィックメモリ社", "韓国", 35, "月末締め 45日"),
]

# (code, name, category, unit, unit_price, unit_cost, safety_stock, lot_size, moq, supplier)
PRODUCTS = [
    ("NX-MCU-32F103", "32bitマイコン（車載グレード）", "半導体", "個", 4_800, 3_600, 500, 500, 1_000, "S001"),
    ("NX-PWR-IGBT-600", "IGBTパワーモジュール 600V", "パワー半導体", "個", 18_500, 14_500, 100, 100, 100, "S003"),
    ("NX-PWR-MOS-100", "低電圧MOSFET 100V", "パワー半導体", "個", 320, 210, 3_000, 1_000, 2_000, "S001"),
    ("NX-SNS-TEMP-01", "温度センサIC", "センサ", "個", 780, 520, 1_000, 500, 500, "S004"),
    ("NX-PWR-IC-5A", "同期整流降圧電源IC 5A", "アナログIC", "個", 1_250, 880, 800, 250, 250, "S002"),
    ("NX-MEM-DDR4-8G", "DDR4 SDRAM 8Gb", "メモリ", "個", 6_400, 5_200, 300, 200, 200, "S005"),
    ("NX-SOC-AUTO-01", "車載情報系SoC", "半導体", "個", 42_000, 34_000, 50, 100, 100, "S002"),
    ("NX-CON-BTB-40", "基板対基板コネクタ 40pin", "コネクタ", "個", 185, 120, 2_000, 2_000, 2_000, "S004"),
    ("NX-SNS-IMG-12", "CMOSイメージセンサ 12MP", "センサ", "個", 9_800, 7_600, 150, 100, 50, "S003"),
    ("NX-MCU-8F042", "8bitマイコン", "半導体", "個", 260, 170, 4_000, 1_000, 1_000, "S001"),
    ("NX-PWR-DCDC-30", "車載DC-DCコンバータ 30W", "電源モジュール", "個", 26_000, 20_500, 60, 50, 50, "S003"),
    ("NX-SW-EMB-LIC", "組込みソフトウェア ライセンス", "ソフトウェア", "式", 1_200_000, 1_000_000, 0, 1, 1, "S004"),
]

# product_code -> (quantity, reserved)
INVENTORY = {
    "NX-MCU-32F103": (2_500, 700),
    "NX-PWR-IGBT-600": (320, 40),
    "NX-PWR-MOS-100": (12_000, 3_000),
    "NX-SNS-TEMP-01": (1_200, 200),
    "NX-PWR-IC-5A": (1_200, 350),
    "NX-MEM-DDR4-8G": (450, 100),
    "NX-SOC-AUTO-01": (60, 10),
    "NX-CON-BTB-40": (9_000, 1_000),
    "NX-SNS-IMG-12": (120, 20),
    "NX-MCU-8F042": (6_500, 500),
    "NX-PWR-DCDC-30": (80, 15),
    "NX-SW-EMB-LIC": (5, 0),
}

PLANS = {
    "2026-12": [
        ("C002", "NX-MCU-32F103", 2_000),
        ("C005", "NX-MCU-32F103", 900),
        ("C001", "NX-SOC-AUTO-01", 120),
        ("C006", "NX-CON-BTB-40", 4_000),
        ("C003", "NX-MEM-DDR4-8G", 300),
        ("C004", "NX-SNS-TEMP-01", 1_200),
        ("C007", "NX-SNS-IMG-12", 80),
        ("C008", "NX-MCU-8F042", 2_000),
        ("C001", "NX-PWR-DCDC-30", 40),
        ("C002", "NX-PWR-IC-5A", 500),
        ("C003", "NX-PWR-IGBT-600", 60),
        ("C006", "NX-PWR-MOS-100", 5_000),
    ],
    "2027-01": [
        ("C002", "NX-MCU-32F103", 2_000),
        ("C005", "NX-MCU-32F103", 1_000),
        ("C001", "NX-SOC-AUTO-01", 100),
        ("C006", "NX-CON-BTB-40", 3_000),
        ("C003", "NX-MEM-DDR4-8G", 350),
        ("C004", "NX-SNS-TEMP-01", 1_300),
        ("C007", "NX-SNS-IMG-12", 90),
        ("C008", "NX-MCU-8F042", 2_200),
        ("C001", "NX-PWR-DCDC-30", 45),
        ("C002", "NX-PWR-IC-5A", 600),
        ("C003", "NX-PWR-IGBT-600", 70),
        ("C006", "NX-PWR-MOS-100", 6_000),
        ("C004", "NX-SW-EMB-LIC", 2),
    ],
    "2027-02": [
        ("C002", "NX-MCU-32F103", 2_200),
        ("C005", "NX-MCU-32F103", 1_100),
        ("C001", "NX-SOC-AUTO-01", 160),
        ("C006", "NX-CON-BTB-40", 4_200),
        ("C003", "NX-MEM-DDR4-8G", 360),
        ("C004", "NX-SNS-TEMP-01", 1_350),
        ("C007", "NX-SNS-IMG-12", 95),
        ("C008", "NX-MCU-8F042", 2_300),
        ("C001", "NX-PWR-DCDC-30", 50),
        ("C002", "NX-PWR-IC-5A", 620),
        ("C003", "NX-PWR-IGBT-600", 75),
        ("C006", "NX-PWR-MOS-100", 6_200),
        ("C004", "NX-SW-EMB-LIC", 2),
    ],
}

FORECAST_RECEIVED = {
    "2026-12": date(2026, 11, 5),
    "2027-01": date(2026, 12, 2),
    "2027-02": date(2026, 12, 5),
}

# 内示の改訂（デモシナリオ：内示増）
FORECAST_REVISIONS = {
    ("2026-12", "C002", "NX-MCU-32F103"): (2, 2_600, date(2026, 12, 10)),
    ("2026-12", "C001", "NX-SOC-AUTO-01"): (2, 140, date(2026, 12, 11)),
    ("2026-12", "C004", "NX-SNS-TEMP-01"): (2, 1_500, date(2026, 12, 12)),
    ("2027-01", "C002", "NX-MCU-32F103"): (2, 4_500, date(2026, 12, 12)),
    ("2027-01", "C001", "NX-SOC-AUTO-01"): (2, 150, date(2026, 12, 12)),
    ("2027-01", "C004", "NX-SNS-TEMP-01"): (2, 1_800, date(2026, 12, 13)),
}

# (order_date, customer, product, qty, delivery_date, status)
ORDERS = [
    # 2026-12
    ("2026-11-18", "C002", "NX-MCU-32F103", 600, "2026-12-10", "出荷済"),
    ("2026-11-25", "C005", "NX-MCU-32F103", 400, "2026-12-20", "受注"),
    ("2026-12-02", "C008", "NX-MCU-32F103", 300, "2026-12-18", "出荷済"),
    ("2026-11-10", "C001", "NX-SOC-AUTO-01", 30, "2026-12-12", "出荷済"),
    ("2026-11-28", "C001", "NX-SOC-AUTO-01", 20, "2026-12-25", "受注"),
    ("2026-11-12", "C006", "NX-CON-BTB-40", 2_000, "2026-12-08", "出荷済"),
    ("2026-11-27", "C004", "NX-CON-BTB-40", 800, "2026-12-19", "受注"),
    ("2026-11-14", "C004", "NX-SNS-TEMP-01", 350, "2026-12-11", "出荷済"),
    ("2026-11-26", "C004", "NX-SNS-TEMP-01", 250, "2026-12-22", "受注"),
    ("2026-11-20", "C003", "NX-MEM-DDR4-8G", 180, "2026-12-15", "受注"),
    ("2026-11-22", "C007", "NX-SNS-IMG-12", 40, "2026-12-16", "出荷済"),
    ("2026-12-01", "C008", "NX-MCU-8F042", 900, "2026-12-24", "受注"),
    ("2026-11-15", "C001", "NX-PWR-DCDC-30", 20, "2026-12-17", "出荷済"),
    ("2026-11-24", "C002", "NX-PWR-IC-5A", 300, "2026-12-21", "受注"),
    ("2026-11-19", "C003", "NX-PWR-IGBT-600", 40, "2026-12-14", "出荷済"),
    ("2026-11-29", "C006", "NX-PWR-MOS-100", 3_000, "2026-12-26", "受注"),
    ("2026-12-03", "C004", "NX-SW-EMB-LIC", 1, "2026-12-27", "出荷済"),
    # 2027-01
    ("2026-11-20", "C002", "NX-MCU-32F103", 700, "2027-01-08", "出荷済"),
    ("2026-12-01", "C002", "NX-MCU-32F103", 500, "2027-01-15", "出荷済"),
    ("2026-12-04", "C002", "NX-MCU-32F103", 700, "2027-01-22", "受注"),
    ("2026-12-08", "C002", "NX-MCU-32F103", 500, "2027-01-29", "受注"),
    ("2026-12-03", "C005", "NX-MCU-32F103", 700, "2027-01-20", "受注"),
    ("2026-11-26", "C001", "NX-SOC-AUTO-01", 45, "2027-01-09", "出荷済"),
    ("2026-12-05", "C001", "NX-SOC-AUTO-01", 40, "2027-01-23", "受注"),
    ("2026-12-09", "C001", "NX-SOC-AUTO-01", 40, "2027-01-30", "受注"),
    ("2026-11-21", "C004", "NX-SNS-TEMP-01", 300, "2027-01-07", "出荷済"),
    ("2026-12-06", "C004", "NX-SNS-TEMP-01", 900, "2027-01-21", "受注"),
    ("2026-11-23", "C006", "NX-CON-BTB-40", 1_000, "2027-01-06", "出荷済"),
    ("2026-12-02", "C006", "NX-CON-BTB-40", 1_300, "2027-01-20", "受注"),
    ("2026-12-07", "C004", "NX-CON-BTB-40", 1_200, "2027-01-27", "受注"),
    ("2026-11-27", "C003", "NX-PWR-IGBT-600", 40, "2027-01-14", "出荷済"),
    ("2026-12-04", "C003", "NX-PWR-IGBT-600", 35, "2027-01-26", "受注"),
    ("2026-12-06", "C001", "NX-PWR-IGBT-600", 25, "2027-01-28", "受注"),
    ("2026-11-25", "C006", "NX-PWR-MOS-100", 3_000, "2027-01-10", "出荷済"),
    ("2026-12-05", "C006", "NX-PWR-MOS-100", 1_500, "2027-01-24", "受注"),
    ("2026-12-10", "C004", "NX-PWR-MOS-100", 1_000, "2027-01-31", "受注"),
    ("2026-11-28", "C002", "NX-PWR-IC-5A", 250, "2027-01-12", "出荷済"),
    ("2026-12-03", "C002", "NX-PWR-IC-5A", 200, "2027-01-25", "受注"),
    ("2026-12-07", "C008", "NX-PWR-IC-5A", 100, "2027-01-29", "受注"),
    ("2026-11-29", "C003", "NX-MEM-DDR4-8G", 250, "2027-01-13", "出荷済"),
    ("2026-12-08", "C003", "NX-MEM-DDR4-8G", 200, "2027-01-26", "受注"),
    ("2026-11-30", "C007", "NX-SNS-IMG-12", 30, "2027-01-16", "出荷済"),
    ("2026-12-09", "C007", "NX-SNS-IMG-12", 40, "2027-01-25", "受注"),
    ("2026-12-01", "C001", "NX-SNS-IMG-12", 30, "2027-01-30", "受注"),
    ("2026-12-02", "C008", "NX-MCU-8F042", 1_800, "2027-01-18", "受注"),
    ("2026-11-24", "C008", "NX-MCU-8F042", 1_000, "2027-01-08", "出荷済"),
    ("2026-12-04", "C001", "NX-PWR-DCDC-30", 42, "2027-01-22", "受注"),
    ("2026-12-06", "C008", "NX-PWR-DCDC-30", 30, "2027-01-11", "出荷済"),
    ("2026-12-05", "C004", "NX-SW-EMB-LIC", 2, "2027-01-15", "受注"),
    ("2026-12-10", "C003", "NX-MCU-32F103", 100, "2027-01-31", "キャンセル"),
    # 2027-02
    ("2026-12-08", "C002", "NX-MCU-32F103", 800, "2027-02-10", "受注"),
    ("2026-12-09", "C005", "NX-MCU-32F103", 500, "2027-02-18", "受注"),
    ("2026-12-10", "C001", "NX-SOC-AUTO-01", 60, "2027-02-12", "受注"),
    ("2026-12-11", "C004", "NX-SNS-TEMP-01", 600, "2027-02-15", "受注"),
    ("2026-12-12", "C006", "NX-CON-BTB-40", 1_500, "2027-02-20", "受注"),
]

# (request_no, product, qty, required_date, status, reason, source, approver_note)
PURCHASE_REQUESTS = [
    ("PR-2026-0091", "NX-MCU-32F103", 900, "2027-01-10", "承認済", "12月内示に対する先行手配", "manual", "承認済（部長決裁）"),
    ("PR-2026-0092", "NX-SOC-AUTO-01", 100, "2027-02-05", "承認待ち", "車載SoC 量産準備分の先行発注", "manual", ""),
    ("PR-2026-0093", "NX-CON-BTB-40", 2_000, "2027-01-25", "承認済", "コネクタ 安全在庫の補充", "manual", "自動承認（閾値未満）"),
    ("PR-2026-0094", "NX-MEM-DDR4-8G", 400, "2027-02-10", "発注済", "メモリ 四半期まとめ発注", "manual", "発注処理済"),
    ("PR-2026-0095", "NX-PWR-DCDC-30", 50, "2027-01-30", "申請中", "DC-DCコンバータ 追加手配", "manual", ""),
    ("PR-2026-0096", "NX-PWR-MOS-100", 5_000, "2026-12-28", "却下", "MOSFET 追加発注", "manual", "在庫水準が十分なため却下"),
    ("PR-2026-0097", "NX-PWR-MOS-100", 25_000, "2027-02-15", "承認待ち", "MOSFET 大口先行手配（内示増対応）", "agent", ""),
]


def seed_if_empty(db: Session) -> bool:
    if db.query(Product).count() > 0:
        return False

    customers: dict[str, Customer] = {}
    for code, name, industry, contact, limit in CUSTOMERS:
        customer = Customer(code=code, name=name, industry=industry, contact=contact, credit_limit=limit)
        db.add(customer)
        customers[code] = customer

    suppliers: dict[str, Supplier] = {}
    for code, name, country, lead_time, terms in SUPPLIERS:
        supplier = Supplier(code=code, name=name, country=country, lead_time_days=lead_time, payment_terms=terms)
        db.add(supplier)
        suppliers[code] = supplier

    db.flush()

    products: dict[str, Product] = {}
    for code, name, category, unit, price, cost, safety, lot, moq, supplier_code in PRODUCTS:
        product = Product(
            code=code,
            name=name,
            category=category,
            unit=unit,
            unit_price=price,
            unit_cost=cost,
            safety_stock=safety,
            lot_size=lot,
            moq=moq,
            supplier_id=suppliers[supplier_code].id,
        )
        db.add(product)
        products[code] = product

    db.flush()

    for code, (quantity, reserved) in INVENTORY.items():
        db.add(Inventory(product_id=products[code].id, warehouse="東京DC", quantity=quantity, reserved=reserved))

    for month, rows in PLANS.items():
        for customer_code, product_code, qty in rows:
            db.add(
                SalesPlan(
                    month=month,
                    customer_id=customers[customer_code].id,
                    product_id=products[product_code].id,
                    plan_qty=qty,
                    previous_qty=qty,
                    updated_by="manual",
                    note="",
                )
            )
            db.add(
                ForecastNotice(
                    customer_id=customers[customer_code].id,
                    product_id=products[product_code].id,
                    target_month=month,
                    quantity=qty,
                    revision=1,
                    received_date=FORECAST_RECEIVED[month],
                )
            )

    for (month, customer_code, product_code), (revision, qty, received) in FORECAST_REVISIONS.items():
        db.add(
            ForecastNotice(
                customer_id=customers[customer_code].id,
                product_id=products[product_code].id,
                target_month=month,
                quantity=qty,
                revision=revision,
                received_date=received,
            )
        )

    for index, (order_date, customer_code, product_code, qty, delivery, status) in enumerate(ORDERS, start=1):
        product = products[product_code]
        order_date_value = date.fromisoformat(order_date)
        db.add(
            SalesOrder(
                order_no=f"SO-{order_date_value.year}-{index:04d}",
                order_date=order_date_value,
                customer_id=customers[customer_code].id,
                product_id=product.id,
                quantity=qty,
                unit_price=product.unit_price,
                amount=qty * product.unit_price,
                delivery_date=date.fromisoformat(delivery),
                status=status,
            )
        )

    for request_no, product_code, qty, required, status, reason, source, note in PURCHASE_REQUESTS:
        product = products[product_code]
        amount = qty * product.unit_cost
        db.add(
            PurchaseRequest(
                request_no=request_no,
                request_date=date(2026, 12, 5),
                product_id=product.id,
                supplier_id=product.supplier_id,
                quantity=qty,
                unit_price=product.unit_cost,
                amount=amount,
                required_date=date.fromisoformat(required),
                status=status,
                approval_required=amount >= APPROVAL_THRESHOLD,
                reason=reason,
                source=source,
                approver_note=note,
            )
        )

    db.add(AppSetting(key="approval_threshold", value=str(APPROVAL_THRESHOLD)))
    db.add(AppSetting(key="company_name", value="ネクスティエレクトロニクス株式会社"))
    db.add(AppSetting(key="currency", value="JPY"))

    db.commit()
    return True
