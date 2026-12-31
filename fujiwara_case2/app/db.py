"""SQLite データアクセス層と業務ロジック。"""

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "trade.db"

SALES_STATUSES = ["下書き", "確定", "出荷済", "完了", "キャンセル"]
PURCHASE_STATUSES = ["下書き", "申請中", "承認済", "却下", "入荷済"]

SALES_TRANSITIONS: dict[str, set[str]] = {
    "下書き": {"確定", "キャンセル"},
    "確定": {"出荷済", "キャンセル"},
    "出荷済": {"完了"},
    "完了": set(),
    "キャンセル": set(),
}

PURCHASE_TRANSITIONS: dict[str, set[str]] = {
    "下書き": {"申請中", "却下"},
    "申請中": {"承認済", "却下"},
    "承認済": {"入荷済"},
    "却下": set(),
    "入荷済": set(),
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    country TEXT NOT NULL,
    lead_time_days INTEGER NOT NULL DEFAULT 14
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL UNIQUE,
    country TEXT NOT NULL DEFAULT '',
    contact TEXT NOT NULL DEFAULT '',
    email TEXT NOT NULL DEFAULT '',
    phone TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    unit TEXT NOT NULL,
    unit_price REAL NOT NULL,
    cost_price REAL NOT NULL,
    supplier_id INTEGER REFERENCES suppliers(id),
    safety_stock INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS inventory (
    product_id INTEGER PRIMARY KEY REFERENCES products(id),
    quantity_on_hand INTEGER NOT NULL DEFAULT 0,
    warehouse TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS sales_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_no TEXT NOT NULL UNIQUE,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    status TEXT NOT NULL DEFAULT '下書き',
    order_date TEXT NOT NULL,
    required_date TEXT NOT NULL DEFAULT '',
    currency TEXT NOT NULL DEFAULT 'JPY',
    total_amount REAL NOT NULL DEFAULT 0,
    notes TEXT NOT NULL DEFAULT '',
    created_by TEXT NOT NULL DEFAULT '手動',
    created_at TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS sales_order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES sales_orders(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    amount REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS purchase_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_no TEXT NOT NULL UNIQUE,
    supplier_id INTEGER NOT NULL REFERENCES suppliers(id),
    sales_order_id INTEGER REFERENCES sales_orders(id),
    status TEXT NOT NULL DEFAULT '下書き',
    request_date TEXT NOT NULL,
    total_amount REAL NOT NULL DEFAULT 0,
    notes TEXT NOT NULL DEFAULT '',
    created_by TEXT NOT NULL DEFAULT '手動',
    created_at TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS purchase_request_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER NOT NULL REFERENCES purchase_requests(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    amount REAL NOT NULL
);

CREATE VIEW IF NOT EXISTS v_inventory AS
SELECT
    p.id AS product_id,
    p.code,
    p.name,
    p.category,
    p.unit,
    p.unit_price,
    p.cost_price,
    p.safety_stock,
    p.supplier_id,
    s.code AS supplier_code,
    s.name AS supplier_name,
    s.lead_time_days,
    i.quantity_on_hand,
    i.warehouse,
    i.updated_at,
    COALESCE((
        SELECT SUM(soi.quantity)
        FROM sales_order_items soi
        JOIN sales_orders so ON so.id = soi.order_id
        WHERE soi.product_id = p.id AND so.status IN ('確定', '出荷済')
    ), 0) AS quantity_reserved,
    COALESCE((
        SELECT SUM(pri.quantity)
        FROM purchase_request_items pri
        JOIN purchase_requests pr ON pr.id = pri.request_id
        WHERE pri.product_id = p.id AND pr.status IN ('下書き', '申請中', '承認済')
    ), 0) AS quantity_on_order
FROM products p
JOIN inventory i ON i.product_id = p.id
LEFT JOIN suppliers s ON s.id = p.supplier_id;
"""

SUPPLIERS = [
    ("S-001", "東都セミコンダクター", "日本", 14),
    ("S-002", "上海微電子部品", "中国", 21),
    ("S-003", "シンガポール・デバイステック", "シンガポール", 18),
    ("S-004", "関西電子部品工業", "日本", 7),
    ("S-005", "欧州パワーセミコンダクターズ", "ドイツ", 28),
    ("S-006", "九州モジュール製作所", "日本", 10),
]

CUSTOMERS = [
    ("C-001", "東海オートモーティブ", "日本", "佐野 直樹", "n.sano@tokaiauto.example", "052-000-1101"),
    ("C-002", "関西モビリティシステムズ", "日本", "森田 由美", "y.morita@kansai-mobility.example", "06-0000-2202"),
    ("C-003", "九州カーエレクトロニクス", "日本", "中村 健太", "k.nakamura@kyushu-car-elec.example", "092-000-3303"),
    ("C-004", "北京新能源車載", "中国", "王 磊", "lei.wang@bj-nev.example", "+86-10-0000-4404"),
    ("C-005", "シンガポール・スマートデバイス", "シンガポール", "Wei Ming Lim", "weiming@sg-smartdev.example", "+65-0000-5505"),
    ("C-006", "ミュンヘン・オートエレクトロニクス", "ドイツ", "Lukas Weber", "l.weber@munich-auto-elec.example", "+49-89-0000-6606"),
    ("C-007", "デトロイト・モビリティ・サプライ", "アメリカ", "Emily Carter", "e.carter@detroit-mobility.example", "+1-313-000-7707"),
    ("C-008", "ソウル・デジタルコンポーネンツ", "韓国", "Park Ji-min", "jimin.park@seoul-digital.example", "+82-2-0000-8808"),
    ("C-009", "台北・エッジAIテック", "台湾", "林 志偉", "chihwei.lin@taipei-edge.example", "+886-2-0000-9909"),
    ("C-010", "バンガロール・エレクトロニクス", "インド", "Arjun Mehta", "arjun.mehta@bengaluru-elec.example", "+91-80-0000-1010"),
]

# code, name, category, unit, unit_price, cost_price, supplier_code, safety_stock, on_hand, warehouse
PRODUCTS = [
    ("P-001", "車載マイコン 32bit MCU", "半導体", "個", 1_850, 1_320, "S-001", 5_000, 12_000, "横浜DC"),
    ("P-002", "パワーMOSFET 100V", "半導体", "個", 320, 210, "S-001", 20_000, 45_000, "横浜DC"),
    ("P-003", "CMOSイメージセンサー 8MP", "半導体", "個", 4_800, 3_500, "S-001", 2_000, 2_500, "横浜DC"),
    ("P-004", "車載Ethernet PHY", "半導体", "個", 2_100, 1_500, "S-001", 3_000, 2_100, "横浜DC"),
    ("P-005", "IGBTモジュール 650V", "パワーデバイス", "個", 18_500, 13_800, "S-005", 500, 1_200, "名古屋DC"),
    ("P-006", "積層セラミックコンデンサ 100μF", "電子部品", "個", 85, 52, "S-002", 50_000, 45_000, "上海保税倉庫"),
    ("P-007", "高周波コネクタ", "電子部品", "個", 420, 260, "S-002", 10_000, 7_800, "横浜DC"),
    ("P-008", "車載リレー 12V", "電子部品", "個", 680, 450, "S-004", 8_000, 9_500, "名古屋DC"),
    ("P-009", "水晶振動子 16MHz", "電子部品", "個", 120, 68, "S-004", 30_000, 42_000, "名古屋DC"),
    ("P-010", "リチウムイオンキャパシタ", "パワーデバイス", "個", 3_200, 2_250, "S-005", 1_500, 900, "名古屋DC"),
    ("P-011", "車載用DC-DCコンバータ", "モジュール", "個", 7_800, 5_600, "S-006", 800, 1_450, "九州DC"),
    ("P-012", "産業用イメージセンサモジュール", "モジュール", "台", 45_000, 31_000, "S-006", 120, 260, "九州DC"),
    ("P-013", "組込みソフトウェア評価キット", "設計・開発", "セット", 88_000, 62_000, "S-006", 40, 18, "九州DC"),
    ("P-014", "半導体テスト用プローブカード", "設計・開発", "枚", 220_000, 165_000, "S-004", 25, 36, "名古屋DC"),
    ("P-015", "車載ミリ波レーダーモジュール", "モジュール", "台", 32_000, 23_000, "S-006", 300, 210, "九州DC"),
    ("P-016", "高信頼性プリント基板 6層", "設計・開発", "枚", 5_600, 4_100, "S-004", 1_000, 1_800, "名古屋DC"),
    ("P-017", "パワーインダクタ 10μH", "電子部品", "個", 260, 170, "S-002", 15_000, 22_000, "上海保税倉庫"),
    ("P-018", "車載コネクタハーネス", "電子部品", "本", 1_450, 980, "S-004", 4_000, 1_600, "名古屋DC"),
    ("P-019", "GaNパワー半導体", "パワーデバイス", "個", 6_800, 4_900, "S-005", 600, 780, "名古屋DC"),
    ("P-020", "組込みLinuxボード", "設計・開発", "台", 38_000, 27_000, "S-006", 150, 95, "九州DC"),
]

# order_date, customer_code, status, notes, items[(product_code, quantity)]
SEED_ORDERS = [
    ("2026-06-08", "C-001", "完了", "車載MCUの定期調達", [("P-001", 2_000), ("P-009", 10_000)]),
    ("2026-06-22", "C-006", "完了", "欧州向け車載センサー案件", [("P-003", 800), ("P-007", 3_000)]),
    ("2026-07-06", "C-002", "完了", "", [("P-005", 50), ("P-010", 200)]),
    ("2026-07-20", "C-009", "完了", "エッジAI評価ボード向け", [("P-012", 30), ("P-020", 20)]),
    ("2026-08-03", "C-003", "完了", "九州工場向け", [("P-006", 40_000), ("P-008", 2_000)]),
    ("2026-08-17", "C-007", "完了", "", [("P-002", 8_000), ("P-017", 6_000)]),
    ("2026-08-31", "C-004", "完了", "中国EV向け", [("P-011", 120), ("P-019", 100)]),
    ("2026-09-14", "C-005", "完了", "", [("P-004", 1_000), ("P-018", 800)]),
    ("2026-09-28", "C-010", "完了", "インド設計センター向け", [("P-013", 8), ("P-016", 200)]),
    ("2026-10-12", "C-008", "完了", "", [("P-001", 1_500), ("P-002", 5_000)]),
    ("2026-10-26", "C-002", "完了", "パワーデバイス追加調達", [("P-005", 35), ("P-019", 80)]),
    ("2026-11-09", "C-006", "完了", "", [("P-003", 600), ("P-004", 500), ("P-009", 8_000)]),
    ("2026-11-20", "C-001", "確定", "12月出荷予定 / 車載カメラ向け", [("P-003", 1_800), ("P-006", 30_000)]),
    ("2026-12-01", "C-007", "確定", "", [("P-012", 20), ("P-015", 60)]),
    ("2026-12-03", "C-005", "確定", "設計センター向け追加案件", [("P-014", 6), ("P-016", 100)]),
    ("2026-12-05", "C-003", "下書き", "年末立ち上げ向け / 在庫不足デモ用", [("P-003", 1_200), ("P-006", 40_000), ("P-007", 9_000)]),
]

# request_date, supplier_code, linked_order_index (1-based, None可), status, notes, items[(product_code, quantity)]
SEED_PURCHASE_REQUESTS = [
    ("2026-07-24", "S-005", 3, "入荷済", "SO-2026-0003 の追加調達", [("P-010", 100)]),
    ("2026-10-16", "S-006", 4, "承認済", "SO-2026-0004 の追加調達", [("P-012", 10)]),
    ("2026-11-26", "S-004", None, "申請中", "安全在庫補充（車載リレー）", [("P-008", 3_000)]),
    ("2026-12-03", "S-001", 12, "下書き", "SO-2026-0012 の追加調達", [("P-004", 500)]),
]


def _connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row is not None else None


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with _connect() as conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            _seed(conn)


def _seed(conn: sqlite3.Connection) -> None:
    for code, name, country, lead_time in SUPPLIERS:
        conn.execute(
            "INSERT INTO suppliers (code, name, country, lead_time_days) VALUES (?, ?, ?, ?)",
            (code, name, country, lead_time),
        )
    supplier_ids = {r["code"]: r["id"] for r in conn.execute("SELECT id, code FROM suppliers")}

    for cust in CUSTOMERS:
        conn.execute(
            "INSERT INTO customers (code, name, country, contact, email, phone) VALUES (?, ?, ?, ?, ?, ?)",
            cust,
        )
    customer_ids = {r["code"]: r["id"] for r in conn.execute("SELECT id, code FROM customers")}

    for p in PRODUCTS:
        code, name, category, unit, price, cost, supplier_code, safety, on_hand, warehouse = p
        cur = conn.execute(
            """INSERT INTO products
               (code, name, category, unit, unit_price, cost_price, supplier_id, safety_stock)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (code, name, category, unit, price, cost, supplier_ids[supplier_code], safety),
        )
        conn.execute(
            "INSERT INTO inventory (product_id, quantity_on_hand, warehouse, updated_at) VALUES (?, ?, ?, ?)",
            (cur.lastrowid, on_hand, warehouse, "2026-12-07 09:00:00"),
        )

    products = {
        r["code"]: dict(r)
        for r in conn.execute("SELECT id, code, unit_price, cost_price FROM products")
    }

    order_ids: list[int] = []
    for idx, (order_date, customer_code, status, notes, items) in enumerate(SEED_ORDERS, start=1):
        order_no = f"SO-2026-{idx:04d}"
        total = sum(products[code]["unit_price"] * qty for code, qty in items)
        cur = conn.execute(
            """INSERT INTO sales_orders
               (order_no, customer_id, status, order_date, required_date, total_amount, notes, created_by, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, '手動', ?)""",
            (
                order_no,
                customer_ids[customer_code],
                status,
                order_date,
                _add_days(order_date, 21),
                total,
                notes,
                f"{order_date} 10:00:00",
            ),
        )
        order_id = cur.lastrowid
        order_ids.append(order_id)
        for code, qty in items:
            price = products[code]["unit_price"]
            conn.execute(
                """INSERT INTO sales_order_items (order_id, product_id, quantity, unit_price, amount)
                   VALUES (?, ?, ?, ?, ?)""",
                (order_id, products[code]["id"], qty, price, price * qty),
            )

    for idx, (req_date, supplier_code, linked_idx, status, notes, items) in enumerate(
        SEED_PURCHASE_REQUESTS, start=1
    ):
        request_no = f"PR-2026-{idx:04d}"
        total = sum(products[code]["cost_price"] * qty for code, qty in items)
        linked_order_id = order_ids[linked_idx - 1] if linked_idx else None
        cur = conn.execute(
            """INSERT INTO purchase_requests
               (request_no, supplier_id, sales_order_id, status, request_date, total_amount, notes, created_by, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, '手動', ?)""",
            (
                request_no,
                supplier_ids[supplier_code],
                linked_order_id,
                status,
                req_date,
                total,
                notes,
                f"{req_date} 14:00:00",
            ),
        )
        request_id = cur.lastrowid
        for code, qty in items:
            price = products[code]["cost_price"]
            conn.execute(
                """INSERT INTO purchase_request_items
                   (request_id, product_id, quantity, unit_price, amount)
                   VALUES (?, ?, ?, ?, ?)""",
                (request_id, products[code]["id"], qty, price, price * qty),
            )


def _add_days(date_str: str, days: int) -> str:
    from datetime import timedelta

    return (datetime.strptime(date_str, "%Y-%m-%d").date() + timedelta(days=days)).isoformat()


def _stock_status(available: int, safety: int) -> str:
    if available < safety:
        return "不足"
    if available < safety * 1.5:
        return "注意"
    return "十分"


def list_inventory(keyword: str = "", category: str = "", low_only: bool = False) -> list[dict]:
    sql = "SELECT * FROM v_inventory WHERE 1=1"
    params: list[Any] = []
    if keyword:
        sql += " AND (code LIKE ? OR name LIKE ? OR category LIKE ?)"
        like = f"%{keyword}%"
        params += [like, like, like]
    if category:
        sql += " AND category = ?"
        params.append(category)
    sql += " ORDER BY code"
    with _connect() as conn:
        rows = [dict(r) for r in conn.execute(sql, params)]
    for r in rows:
        r["quantity_available"] = r["quantity_on_hand"] - r["quantity_reserved"]
        r["stock_status"] = _stock_status(r["quantity_available"], r["safety_stock"])
    if low_only:
        rows = [r for r in rows if r["stock_status"] == "不足"]
    return rows


def get_inventory_item(code: str) -> dict | None:
    rows = list_inventory()
    for row in rows:
        if row["code"].lower() == code.lower():
            return row
    return None


def list_products(keyword: str = "") -> list[dict]:
    return list_inventory(keyword=keyword)


def list_categories() -> list[str]:
    with _connect() as conn:
        return [r[0] for r in conn.execute("SELECT DISTINCT category FROM products ORDER BY category")]


def list_suppliers() -> list[dict]:
    with _connect() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM suppliers ORDER BY code")]


def list_customers(keyword: str = "") -> list[dict]:
    sql = "SELECT * FROM customers"
    params: list[Any] = []
    if keyword:
        sql += " WHERE name LIKE ? OR code LIKE ? OR country LIKE ?"
        like = f"%{keyword}%"
        params = [like, like, like]
    sql += " ORDER BY code"
    with _connect() as conn:
        return [dict(r) for r in conn.execute(sql, params)]


def _next_number(conn: sqlite3.Connection, table: str, column: str, prefix: str) -> str:
    year = date.today().year
    pattern = f"{prefix}-{year}-%"
    row = conn.execute(
        f"SELECT {column} FROM {table} WHERE {column} LIKE ? ORDER BY {column} DESC LIMIT 1",
        (pattern,),
    ).fetchone()
    seq = int(row[0].split("-")[-1]) + 1 if row else 1
    return f"{prefix}-{year}-{seq:04d}"


def _get_or_create_customer(conn: sqlite3.Connection, name: str) -> int:
    name = name.strip()
    row = conn.execute("SELECT id FROM customers WHERE name = ?", (name,)).fetchone()
    if row:
        return row["id"]
    max_code = conn.execute("SELECT code FROM customers ORDER BY code DESC LIMIT 1").fetchone()
    next_seq = int(max_code[0].split("-")[-1]) + 1 if max_code else 1
    code = f"C-{next_seq:03d}"
    cur = conn.execute(
        "INSERT INTO customers (code, name, country, contact, email, phone) VALUES (?, ?, '未登録', '', '', '')",
        (code, name),
    )
    return cur.lastrowid


def create_sales_order(
    customer_name: str,
    items: list[dict],
    required_date: str = "",
    notes: str = "",
    created_by: str = "手動",
    status: str = "下書き",
) -> dict:
    if not customer_name.strip():
        raise ValueError("顧客名は必須です")
    if not items:
        raise ValueError("明細が1件もありません")
    if status not in SALES_STATUSES:
        raise ValueError(f"不正なステータスです: {status}")

    with _connect() as conn:
        product_map = {
            r["code"]: dict(r) for r in conn.execute("SELECT id, code, name, unit_price FROM products")
        }
        normalized = []
        for item in items:
            code = str(item.get("product_code", "")).strip()
            if code not in product_map:
                raise ValueError(f"商品コードが見つかりません: {code}")
            qty = int(item.get("quantity", 0))
            if qty <= 0:
                raise ValueError(f"数量は1以上で指定してください: {code}")
            price = item.get("unit_price")
            price = float(price) if price not in (None, "") else float(product_map[code]["unit_price"])
            normalized.append(
                {"product_id": product_map[code]["id"], "quantity": qty, "unit_price": price, "amount": price * qty}
            )

        customer_id = _get_or_create_customer(conn, customer_name)
        order_no = _next_number(conn, "sales_orders", "order_no", "SO")
        today = date.today().isoformat()
        required = required_date or _add_days(today, 21)
        total = sum(x["amount"] for x in normalized)
        cur = conn.execute(
            """INSERT INTO sales_orders
               (order_no, customer_id, status, order_date, required_date, total_amount, notes, created_by, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (order_no, customer_id, status, today, required, total, notes, created_by, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        order_id = cur.lastrowid
        for item in normalized:
            conn.execute(
                """INSERT INTO sales_order_items (order_id, product_id, quantity, unit_price, amount)
                   VALUES (?, ?, ?, ?, ?)""",
                (order_id, item["product_id"], item["quantity"], item["unit_price"], item["amount"]),
            )
    return get_sales_order(order_no)


def list_sales_orders(status: str = "", keyword: str = "") -> list[dict]:
    sql = """
        SELECT so.*, c.name AS customer_name, c.code AS customer_code, c.country AS customer_country,
               (SELECT COUNT(*) FROM sales_order_items i WHERE i.order_id = so.id) AS item_count
        FROM sales_orders so JOIN customers c ON c.id = so.customer_id
        WHERE 1=1
    """
    params: list[Any] = []
    if status:
        sql += " AND so.status = ?"
        params.append(status)
    if keyword:
        sql += " AND (so.order_no LIKE ? OR c.name LIKE ? OR so.notes LIKE ?)"
        like = f"%{keyword}%"
        params += [like, like, like]
    sql += " ORDER BY so.order_date DESC, so.id DESC"
    with _connect() as conn:
        return [dict(r) for r in conn.execute(sql, params)]


def _reserved_other(conn: sqlite3.Connection, product_id: int, exclude_order_id: int) -> int:
    row = conn.execute(
        """SELECT COALESCE(SUM(soi.quantity), 0)
           FROM sales_order_items soi JOIN sales_orders so ON so.id = soi.order_id
           WHERE soi.product_id = ? AND so.id <> ? AND so.status IN ('確定', '出荷済')""",
        (product_id, exclude_order_id),
    ).fetchone()
    return int(row[0])


def _on_order(conn: sqlite3.Connection, product_id: int) -> int:
    row = conn.execute(
        """SELECT COALESCE(SUM(pri.quantity), 0)
           FROM purchase_request_items pri JOIN purchase_requests pr ON pr.id = pri.request_id
           WHERE pri.product_id = ? AND pr.status IN ('下書き', '申請中', '承認済')""",
        (product_id,),
    ).fetchone()
    return int(row[0])


def get_sales_order(order_no: str) -> dict:
    with _connect() as conn:
        row = conn.execute(
            """SELECT so.*, c.name AS customer_name, c.code AS customer_code, c.country AS customer_country,
                      c.contact AS customer_contact, c.email AS customer_email
               FROM sales_orders so JOIN customers c ON c.id = so.customer_id
               WHERE so.order_no = ?""",
            (order_no,),
        ).fetchone()
        if row is None:
            raise KeyError(f"販売注文が見つかりません: {order_no}")
        order = dict(row)
        item_rows = conn.execute(
            """SELECT soi.*, p.code AS product_code, p.name AS product_name, p.category, p.unit,
                      p.safety_stock, p.cost_price, s.name AS supplier_name,
                      i.quantity_on_hand
               FROM sales_order_items soi
               JOIN products p ON p.id = soi.product_id
               JOIN inventory i ON i.product_id = p.id
               LEFT JOIN suppliers s ON s.id = p.supplier_id
               WHERE soi.order_id = ? ORDER BY soi.id""",
            (order["id"],),
        ).fetchall()

        items = []
        shortages = []
        for r in item_rows:
            item = dict(r)
            reserved_other = _reserved_other(conn, item["product_id"], order["id"])
            on_order = _on_order(conn, item["product_id"])
            available_for_order = max(0, item["quantity_on_hand"] - reserved_other)
            shortage = max(0, item["quantity"] - available_for_order - on_order)
            item["quantity_reserved_other"] = reserved_other
            item["quantity_available_for_order"] = available_for_order
            item["quantity_on_order"] = on_order
            item["shortage"] = shortage
            items.append(item)
            if shortage > 0:
                shortages.append(
                    {
                        "product_id": item["product_id"],
                        "product_code": item["product_code"],
                        "product_name": item["product_name"],
                        "quantity": shortage,
                        "required_quantity": item["quantity"],
                        "available_quantity": available_for_order,
                        "on_order_quantity": on_order,
                        "unit": item["unit"],
                        "supplier_name": item["supplier_name"],
                        "cost_price": item["cost_price"],
                    }
                )
        order["items"] = items
        order["shortages"] = shortages
        return order


def update_sales_order_status(order_no: str, new_status: str) -> dict:
    with _connect() as conn:
        row = conn.execute("SELECT id, status FROM sales_orders WHERE order_no = ?", (order_no,)).fetchone()
        if row is None:
            raise KeyError(f"販売注文が見つかりません: {order_no}")
        allowed = SALES_TRANSITIONS.get(row["status"], set())
        if new_status not in allowed:
            raise ValueError(f"{row['status']} から {new_status} へは変更できません")
        conn.execute("UPDATE sales_orders SET status = ? WHERE id = ?", (new_status, row["id"]))
    return get_sales_order(order_no)


def list_purchase_requests(status: str = "", keyword: str = "") -> list[dict]:
    sql = """
        SELECT pr.*, s.name AS supplier_name, s.code AS supplier_code, s.country AS supplier_country,
               so.order_no AS sales_order_no, c.name AS customer_name,
               (SELECT COUNT(*) FROM purchase_request_items i WHERE i.request_id = pr.id) AS item_count
        FROM purchase_requests pr
        JOIN suppliers s ON s.id = pr.supplier_id
        LEFT JOIN sales_orders so ON so.id = pr.sales_order_id
        LEFT JOIN customers c ON c.id = so.customer_id
        WHERE 1=1
    """
    params: list[Any] = []
    if status:
        sql += " AND pr.status = ?"
        params.append(status)
    if keyword:
        sql += " AND (pr.request_no LIKE ? OR s.name LIKE ? OR so.order_no LIKE ? OR pr.notes LIKE ?)"
        like = f"%{keyword}%"
        params += [like, like, like, like]
    sql += " ORDER BY pr.request_date DESC, pr.id DESC"
    with _connect() as conn:
        return [dict(r) for r in conn.execute(sql, params)]


def get_purchase_request(request_no: str) -> dict:
    with _connect() as conn:
        row = conn.execute(
            """SELECT pr.*, s.name AS supplier_name, s.code AS supplier_code, s.country AS supplier_country,
                      s.lead_time_days, so.order_no AS sales_order_no, c.name AS customer_name
               FROM purchase_requests pr
               JOIN suppliers s ON s.id = pr.supplier_id
               LEFT JOIN sales_orders so ON so.id = pr.sales_order_id
               LEFT JOIN customers c ON c.id = so.customer_id
               WHERE pr.request_no = ?""",
            (request_no,),
        ).fetchone()
        if row is None:
            raise KeyError(f"購買申請が見つかりません: {request_no}")
        request = dict(row)
        request["items"] = [
            dict(r)
            for r in conn.execute(
                """SELECT pri.*, p.code AS product_code, p.name AS product_name, p.category, p.unit
                   FROM purchase_request_items pri JOIN products p ON p.id = pri.product_id
                   WHERE pri.request_id = ? ORDER BY pri.id""",
                (request["id"],),
            )
        ]
        return request


def create_purchase_requests_for_order(order_no: str, items: list[dict] | None = None) -> dict:
    order = get_sales_order(order_no)
    if items:
        normalized: list[dict] = []
        with _connect() as conn:
            for item in items:
                code = str(item.get("product_code", "")).strip()
                product = conn.execute(
                    "SELECT id, code, name, cost_price, unit FROM products WHERE code = ?", (code,)
                ).fetchone()
                if product is None:
                    raise ValueError(f"商品コードが見つかりません: {code}")
                qty = int(item.get("quantity", 0))
                if qty <= 0:
                    raise ValueError(f"数量は1以上で指定してください: {code}")
                price = item.get("unit_price")
                price = float(price) if price not in (None, "") else float(product["cost_price"])
                normalized.append(
                    {
                        "product_id": product["id"],
                        "product_code": product["code"],
                        "product_name": product["name"],
                        "unit": product["unit"],
                        "quantity": qty,
                        "unit_price": price,
                        "amount": qty * price,
                        "reason": "指定数量",
                    }
                )
    else:
        normalized = []
        for s in order["shortages"]:
            price = float(s["cost_price"])
            normalized.append(
                {
                    "product_id": s["product_id"],
                    "product_code": s["product_code"],
                    "product_name": s["product_name"],
                    "unit": s["unit"],
                    "quantity": int(s["quantity"]),
                    "unit_price": price,
                    "amount": price * int(s["quantity"]),
                    "reason": f"在庫不足分（必要 {s['required_quantity']} / 引当可能在庫 {s['available_quantity']}）",
                }
            )

    if not normalized:
        return {
            "created": [],
            "message": "この注文に不足している商品はありません。購買申請は作成されませんでした。",
            "shortages": order["shortages"],
        }

    created = []
    with _connect() as conn:
        supplier_rows = conn.execute(
            """SELECT p.id AS product_id, s.id AS supplier_id, s.code AS supplier_code, s.name AS supplier_name
               FROM products p JOIN suppliers s ON s.id = p.supplier_id
               WHERE p.id IN ({})""".format(",".join("?" * len(normalized))),
            [i["product_id"] for i in normalized],
        ).fetchall()
        supplier_map = {r["product_id"]: dict(r) for r in supplier_rows}

        grouped: dict[int, list[dict]] = {}
        for item in normalized:
            info = supplier_map[item["product_id"]]
            grouped.setdefault(info["supplier_id"], []).append(item)

        today = date.today().isoformat()
        for supplier_id, group in grouped.items():
            request_no = _next_number(conn, "purchase_requests", "request_no", "PR")
            total = sum(i["amount"] for i in group)
            notes = f"販売注文 {order_no} の不足分を補充"
            cur = conn.execute(
                """INSERT INTO purchase_requests
                   (request_no, supplier_id, sales_order_id, status, request_date, total_amount, notes, created_by, created_at)
                   VALUES (?, ?, ?, '下書き', ?, ?, ?, 'AIエージェント', ?)""",
                (request_no, supplier_id, order["id"], today, total, notes, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            request_id = cur.lastrowid
            for i in group:
                conn.execute(
                    """INSERT INTO purchase_request_items (request_id, product_id, quantity, unit_price, amount)
                       VALUES (?, ?, ?, ?, ?)""",
                    (request_id, i["product_id"], i["quantity"], i["unit_price"], i["amount"]),
                )
            created.append(get_purchase_request_in_conn(conn, request_no))

    return {
        "created": created,
        "message": f"{len(created)} 件の購買申請ドラフトを作成しました。",
        "sales_order_no": order_no,
        "shortages": order["shortages"],
    }


def get_purchase_request_in_conn(conn: sqlite3.Connection, request_no: str) -> dict:
    row = conn.execute(
        """SELECT pr.*, s.name AS supplier_name, s.code AS supplier_code, s.country AS supplier_country,
                  so.order_no AS sales_order_no
           FROM purchase_requests pr JOIN suppliers s ON s.id = pr.supplier_id
           LEFT JOIN sales_orders so ON so.id = pr.sales_order_id
           WHERE pr.request_no = ?""",
        (request_no,),
    ).fetchone()
    result = dict(row)
    result["items"] = [
        dict(r)
        for r in conn.execute(
            """SELECT pri.*, p.code AS product_code, p.name AS product_name, p.unit
               FROM purchase_request_items pri JOIN products p ON p.id = pri.product_id
               WHERE pri.request_id = ? ORDER BY pri.id""",
            (result["id"],),
        )
    ]
    return result


def update_purchase_request_status(request_no: str, new_status: str) -> dict:
    with _connect() as conn:
        row = conn.execute("SELECT id, status FROM purchase_requests WHERE request_no = ?", (request_no,)).fetchone()
        if row is None:
            raise KeyError(f"購買申請が見つかりません: {request_no}")
        allowed = PURCHASE_TRANSITIONS.get(row["status"], set())
        if new_status not in allowed:
            raise ValueError(f"{row['status']} から {new_status} へは変更できません")
        conn.execute("UPDATE purchase_requests SET status = ? WHERE id = ?", (new_status, row["id"]))
    return get_purchase_request(request_no)


def _month_shift(year: int, month: int, delta: int) -> tuple[int, int]:
    index = year * 12 + (month - 1) + delta
    return index // 12, index % 12 + 1


def dashboard_summary() -> dict:
    today = date.today()
    current_month = today.strftime("%Y-%m")
    with _connect() as conn:
        revenue = conn.execute(
            """SELECT COALESCE(SUM(total_amount), 0) FROM sales_orders
               WHERE substr(order_date, 1, 7) = ? AND status IN ('確定', '出荷済', '完了')""",
            (current_month,),
        ).fetchone()[0]
        order_count = conn.execute(
            "SELECT COUNT(*) FROM sales_orders WHERE substr(order_date, 1, 7) = ?", (current_month,)
        ).fetchone()[0]
        pending_requests = conn.execute(
            "SELECT COUNT(*) FROM purchase_requests WHERE status IN ('下書き', '申請中')"
        ).fetchone()[0]
        draft_orders = conn.execute("SELECT COUNT(*) FROM sales_orders WHERE status = '下書き'").fetchone()[0]

    inventory = list_inventory()
    low_stock = [r for r in inventory if r["stock_status"] == "不足"]
    inventory_value = sum(r["quantity_on_hand"] * r["cost_price"] for r in inventory)

    months = []
    with _connect() as conn:
        for delta in range(-5, 1):
            y, m = _month_shift(today.year, today.month, delta)
            ym = f"{y:04d}-{m:02d}"
            row = conn.execute(
                """SELECT COALESCE(SUM(total_amount), 0), COUNT(*) FROM sales_orders
                   WHERE substr(order_date, 1, 7) = ? AND status IN ('確定', '出荷済', '完了')""",
                (ym,),
            ).fetchone()
            months.append({"month": ym, "label": f"{m}月", "revenue": row[0], "count": row[1]})

    return {
        "month": current_month,
        "month_revenue": revenue,
        "month_order_count": order_count,
        "draft_order_count": draft_orders,
        "pending_purchase_requests": pending_requests,
        "low_stock_count": len(low_stock),
        "inventory_value": inventory_value,
        "monthly_sales": months,
        "recent_orders": list_sales_orders()[:6],
        "low_stock_items": sorted(low_stock, key=lambda r: r["quantity_available"])[:6],
    }
