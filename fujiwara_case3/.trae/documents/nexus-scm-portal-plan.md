# ネクスティエレクトロニクス 販売・仕入・在庫管理（進銷存）システム 実装計画

## 1. 概要

半導体・電子部品商社「ネクスティエレクトロニクス（NEXTY Electronics）」向けの、AI 機能デモ用 Web アプリケーションを新規構築する。

- 販売計画・販売注文・在庫・購買申請を 1 つの画面群で扱う「進銷存」システム
- 生産管理モジュールは実装しない／ログインなし
- 販売エージェント（チャット）が「内示増 → 不足数量の確定 → 販売計画更新 → 購買申請（高額は決裁待ち）」を一気通貫で支援する

### 確定済みの方針（ユーザー回答）
| 項目 | 決定 |
| --- | --- |
| エージェントの書込み | **提案 → ユーザー確認 → 実行**（確認後にのみ更新系ツールを呼ぶ） |
| 高額購買申請の決裁 | **金額閾値（¥3,000,000）以上は「承認待ち」、未満は「自動承認」**。画面から承認/却下可能 |

---

## 2. 現状分析（Phase 1 の調査結果）

- ワークスペース `c:\EEE\code\08_work\fujiwara_case3` は**完全に空**（既存コード・git・設定なし）。ゼロからの構築。
- 実行環境: Python 3.13.11 / pip 25.3 / Node v24.21.0（Node は不要）
- 必要ライブラリは**すでにインストール済み**で、追加インストールなしで動作可能:
  - `fastapi 0.128.0`, `uvicorn 0.40.0`, `starlette 0.50.0`, `sse-starlette 3.6.0`, `python-dotenv 1.1.0`, `SQLAlchemy 2.0.45`, `pydantic 2.14.3`
  - `deepagents 0.7.38`, `langchain 1.5.0`, `langchain-core 1.8.1`, `langchain-openai 1.1.7`, `langgraph 1.2.22`, `langgraph-checkpoint 4.3.2`
- 検証済み API:
  - `create_deep_agent(model, tools=..., system_prompt=..., checkpointer=...)` → `CompiledStateGraph`
  - 既定バックエンドは `StateBackend`（仮想FS）で、**ローカルディスクにファイルを書き出さない**
  - `from langgraph.checkpoint.memory import InMemorySaver` / `from langchain_core.tools import tool` が利用可能
  - `ChatOpenAI(model=..., api_key=..., base_url=...)` で DeepSeek の OpenAI 互換 API を指定可能
- 注意: DeepSeek の API キーは**コード・ログ・コマンドラインに直書きしない**。`.env` からのみ読み込み、検証はアプリ起動経由で行う。

---

## 3. アーキテクチャ

```
ブラウザ（HTML/CSS/Vanilla JS, ES Modules, ビルド不要）
   │  fetch (JSON) / fetch + ReadableStream (SSE)
   ▼
FastAPI (backend/main.py)  ── 静的ファイル配信（frontend/）＋ /api/*
   │
   ├─ services/analytics.py : 需給・不足・KPI 計算（API とエージェントで共用）
   ├─ routers/*.py          : マスタ・計画・注文・在庫・購買・ダッシュボード
   ├─ agent/tools.py        : LangChain ツール（DB アクセス）
   └─ agent/runtime.py      : create_deep_agent + DeepSeek + SSE 変換
   ▼
SQLite (data/nexus.db)  ※起動時にテーブル作成＋初回のみシード
```

- DB セッションはリクエスト／ツール呼び出しごとに生成（スレッド共有なし）
- SQLite 接続時 `PRAGMA journal_mode=WAL` / `busy_timeout=5000` / `foreign_keys=ON` を設定
- 会話履歴はファイル保持（`data/memory/short_term/<session_id>.json`）。長期記憶は `data/memory/long_term.json`。フロントが `session_id` を localStorage 保持
- エージェントは初回チャット時に遅延生成（`threading.Lock` でガード）。API キー不備でもサーバは起動する

---

## 4. データモデル（SQLAlchemy / SQLite）

`backend/models.py`

| テーブル | 主なカラム |
| --- | --- |
| `customers` 顧客 | id, code, name, industry, contact, credit_limit, created_at |
| `suppliers` 仕入先 | id, code, name, country, lead_time_days, payment_terms |
| `products` 商品 | id, code, name, category, unit, unit_price(販売単価), unit_cost, safety_stock, lot_size, moq, supplier_id FK |
| `inventory` 在庫 | id, product_id FK unique, warehouse, quantity, reserved, updated_at |
| `sales_plans` 販売計画 | id, month('YYYY-MM'), customer_id FK, product_id FK, plan_qty, previous_qty, updated_by('manual'/'agent'), note, updated_at。`(month, customer_id, product_id)` unique |
| `forecast_notices` 内示 | id, customer_id FK, product_id FK, target_month, quantity, revision, received_date。`(customer, product, target_month, revision)` unique |
| `sales_orders` 販売注文 | id, order_no, order_date, customer_id FK, product_id FK, quantity, unit_price, amount, delivery_date, status, created_at |
| `purchase_requests` 購買申請 | id, request_no, request_date, product_id FK, supplier_id FK, quantity, unit_price, amount, required_date, status, approval_required, reason, source('manual'/'agent'), approver_note, decided_at, created_at |
| `app_settings` 設定 | key(PK), value（`approval_threshold`=3000000, `company_name`, `currency`=JPY） |

ステータス定義:
- 販売注文: `受注` / `出荷待ち` / `出荷済` / `完了` / `キャンセル`（受注残＝`受注`+`出荷待ち`）
- 購買申請: `申請中` / `承認待ち` / `承認済` / `却下` / `発注済`（入荷予定＝`承認済`+`発注済`）

---

## 5. 需給・不足数量の計算ロジック

`backend/services/analytics.py`（**唯一の計算実装**。API・エージェント双方が利用）

対象月 `M`、商品 `p` について:

```
受注残(p, M)   = Σ sales_orders.quantity  status ∈ {受注, 出荷待ち} かつ delivery_date ∈ M
計画数量(p, M) = Σ sales_plans.plan_qty
内示残(p, M)   = max(0, 計画数量 - 当月の受注数量(ステータス問わずキャンセル除く))
需要(p, M)     = 受注残 + 内示残 + 安全在庫
供給(p, M)     = 有効在庫(quantity - reserved) + 入荷予定(status ∈ {承認済, 発注済} かつ required_date <= 月末)
不足(p, M)     = max(0, 需要 - 供給)
推奨発注数      = ceil(不足 / lot_size) * lot_size   （不足 > 0 かつ MOQ 未満なら MOQ に切上げ）
発注金額        = 推奨発注数 * unit_price
決裁要否        = 発注金額 >= approval_threshold
```

内示増の検出:
```
各 (customer, product, target_month) の最新 revision と 1 つ前の revision を比較し
delta = latest.quantity - prev.quantity > 0 のものを「内示増」として返す
```

返却する行には内訳（受注残・計画・内示残・在庫・入荷予定・安全在庫・不足・推奨数・金額・決裁要否）を含め、
エージェントが**根拠をそのまま説明できる**形にする。

---

## 6. API 一覧（`/api`）

| メソッド | パス | 用途 |
| --- | --- | --- |
| GET | `/api/health` | 稼働確認・モデル名表示（キーは返さない） |
| GET | `/api/master/customers` | 顧客一覧 |
| GET | `/api/master/suppliers` | 仕入先一覧 |
| GET | `/api/master/products` | 商品一覧（仕入先名含む） |
| GET | `/api/master/months` | 計画・注文に存在する月一覧＋当月 |
| GET | `/api/dashboard/summary?month=` | KPI（計画金額・受注残・在庫評価額・不足SKU数・承認待ち件数/金額）＋不足アラート＋内示増 |
| GET | `/api/shortages?month=` | 不足一覧（商品別内訳） |
| GET | `/api/forecast-increases?month=` | 内示増一覧 |
| GET | `/api/sales-plans?month=&customer_id=&product_id=` | 販売計画一覧（内示の最新版・前回比・版数、受注・不足を併記） |
| PATCH | `/api/sales-plans/{id}` | 内示の変更（新しいバージョンとして登録し、計画数量を同期。updated_by='manual'） |
| GET | `/api/sales-plans/{id}/forecasts` | 内示のバージョン履歴（版・数量・前回比・受領日・変更理由） |
| POST | `/api/sales-plans/{id}/forecast` | 内示数量の変更（月内で何回でも可。直前版と同数量なら版を増やさない） |
| GET | `/api/sales-orders?month=&customer_id=&status=` | 販売注文一覧 |
| POST | `/api/sales-orders` | 販売注文の登録（order_no 自動採番） |
| PATCH | `/api/sales-orders/{id}` | ステータス更新 |
| GET | `/api/inventory?q=` | 在庫一覧（参照のみ／入出庫なし） |
| GET | `/api/purchase-requests?status=&month=` | 購買申請一覧 |
| POST | `/api/purchase-requests` | 購買申請の登録（金額で自動判定） |
| PATCH | `/api/purchase-requests/{id}/status` | 承認 / 却下 / 発注済 |
| POST | `/api/agent/chat` | SSE チャット（下記プロトコル） |
| GET | `/api/agent/suggestions` | 推奨プロンプト例 |

バリデーション: 数量 > 0、月形式 `YYYY-MM`、存在しない FK は 404/422。金額はサーバ側で再計算（クライアント値を信用しない）。

---

## 7. 販売エージェント設計

### 7.1 モデル設定
`backend/agent/runtime.py`
```python
ChatOpenAI(
    model=os.getenv("DEEPSEEK_MODEL_NAME", "deepseek-flash"),
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
    temperature=0.1,
    timeout=90,
    max_retries=2,
)
```
`create_deep_agent(model=llm, tools=TOOLS, system_prompt=SYSTEM_PROMPT, checkpointer=InMemorySaver())`

### 7.2 ツール（`backend/agent/tools.py`）

| ツール | 種別 | 内容 |
| --- | --- | --- |
| `get_dashboard_summary(month=None)` | 参照 | KPI と不足/内示増の要約 |
| `get_forecast_increases(month=None)` | 参照 | 内示増一覧（顧客・商品・前回数量・今回数量・増加数） |
| `analyze_shortage(product_code=None, month=None)` | 参照 | 不足試算の内訳（需要/供給/不足/推奨発注数/金額/決裁要否） |
| `get_inventory_status(product_code=None)` | 参照 | 在庫・引当・有効在庫・安全在庫 |
| `get_open_orders(customer_name=None, product_code=None)` | 参照 | 受注残の集計 |
| `get_sales_plan(month, customer_name=None)` | 参照 | 販売計画と内示の状況 |
| `list_purchase_requests(status=None)` | 参照 | 購買申請の状況（承認待ち件数など） |
| `update_sales_plan(plan_id, new_qty, reason)` | **更新** | 内示の変更（新バージョンとして登録し計画数量を同期、updated_by='agent'） |
| `create_purchase_request(product_code, quantity, required_date, reason)` | **更新** | 購買申請の作成。単価・金額・仕入先・ロット調整はサーバ側で算出し、閾値以上なら `承認待ち`、未満なら `承認済`(自動承認) |

- ツールは同期関数＋`@tool`。各ツールが自前で `SessionLocal()` を開き、`finally` で close
- 更新系ツールの戻り値は「何がどう変わったか」を JSON 文字列で返す（差分をチャットで説明できるように）
- 内部ツール（write_todos / ファイル操作 / サブエージェント）は SSE 通知から除外

### 7.3 システムプロンプト（`backend/agent/prompt.py`, 日本語）
- 役割: ネクスティエレクトロニクス 販売企画部の販売計画アシスタント
- 鉄則:
  1. 数値は必ずツール結果に基づく（推測・創作禁止）。根拠（受注残・内示残・在庫・入荷予定）を併記
  2. **更新系ツールは、ユーザーが「実行して」「反映して」等で明示的に承認した後にのみ呼ぶ**。それまでは提案のみ
  3. 金額が閾値以上の場合は「決裁（承認）が必要」と明示し、承認待ちになることを伝える
  4. ファイル操作・タスク管理ツールは使わない（回答はチャット本文で完結）
  5. 回答は日本語、簡潔な箇条書き／小さい表。最後に「次に必要なアクション」を 1〜3 行
- 標準手順（内示増対応）: `get_forecast_increases` → `analyze_shortage` → 提案 → （承認）→ `update_sales_plan` → `create_purchase_request` → 結果サマリ

### 7.4 SSE プロトコル（`POST /api/agent/chat`）
リクエスト: `{ "session_id": "uuid", "message": "..." }` → `text/event-stream`

| event | data | 用途 |
| --- | --- | --- |
| `meta` | `{session_id}` | 開始通知 |
| `token` | `{text}` | 応答テキストの差分 |
| `tool_call` | `{name, label, args}` | ツール実行開始（日本語ラベル） |
| `tool_result` | `{name, label, summary}` | ツール結果の要約（最大 300 文字） |
| `data_changed` | `{entities: ["sales_plans","purchase_requests"]}` | 更新系ツール完了 → 画面再読込トリガー |
| `error` | `{message}` | 分かりやすい日本語エラー（キー不備・タイムアウト等） |
| `done` | `{elapsed_ms}` | 完了 |

実装: `agent.astream_events(input, config={"configurable": {"thread_id": session_id}}, version="v2")` を
`EventSourceResponse` で中継。`on_chat_model_stream` は本文ノードのチャンクのみ送出（ノード名は実装時にログで確認し、
不明な場合は全チャンク送出にフォールバック）。`on_tool_start`/`on_tool_end` は業務ツール名のホワイトリストで判定。
例外は握りつぶさず `error` イベントに変換する。

---

## 8. フロントエンド

`frontend/`（ビルド不要・ES Modules・外部 CDN なし）

```
index.html
css/styles.css
js/app.js          … サイドバー／ハッシュルーター／共通レイアウト
js/api.js          … fetch ラッパー＋SSE パーサー
js/ui.js           … テーブル・バッジ・モーダル・トースト・数値/日付フォーマット・簡易Markdown
js/views/dashboard.js
js/views/plans.js
js/views/orders.js
js/views/inventory.js
js/views/purchase.js
js/agent.js        … チャットパネル（SSE 受信・ツール表示・更新通知）
```

### 画面構成
| 画面 | 内容 |
| --- | --- |
| ダッシュボード | KPI 5 枚（当月販売計画金額 / 受注残 / 在庫評価額 / 不足 SKU 数 / 承認待ち金額）、不足アラート表、内示増リスト、承認待ち購買申請。各行から「エージェントに相談」で文脈付きプロンプトを起動 |
| 販売計画 | 月セレクタ＋顧客/商品フィルタ。内示（最新版の数量・版数・前回比の増減）・受注残・不足・更新者（AI 更新バッジ）・更新日時。内示は「変更」で新しい版として登録し、「履歴」で版の一覧を表示。不足行は赤系ハイライト |
| 販売注文 | 一覧＋ステータスフィルタ、新規登録モーダル、ステータス更新 |
| 在庫 | 商品・倉庫・在庫数・引当・有効在庫・安全在庫・状態（適正/注意/不足）。参照のみ |
| 購買申請 | 一覧＋ステータスフィルタ、明細モーダル、承認/却下ボタン、`決裁要` バッジ、AI 作成バッジ |
| 販売エージェント | 右下フローティングボタン → 右サイドのスライドオーバー。メッセージ、ツール実行チップ、提案チップ、「新規会話」、送信中は停止ボタン |

### デザイン方針
- エンタープライズ向け: ダークネイビーのサイドバー（#0f172a）＋ライトグレー本文（#f5f7fb）＋白カード＋ティール/ブルーのアクセント
- フォントはシステムフォント（"Hiragino Kaku Gothic ProN", "Yu Gothic UI", Meiryo, sans-serif）。外部フォント読み込みなし
- 数字は `font-variant-numeric: tabular-nums` で右寄せ、ステータスは色付きバッジ
- 1024px 未満でサイドバーをアイコン幅に縮小、チャットは全幅オーバーレイ
- 空状態・ローディング（スケルトン）・エラートーストを用意

---

## 9. シードデータ（`backend/seed.py`, 決定的）

会社: ネクスティエレクトロニクス株式会社（トヨタ通商の完全子会社／半導体・電子部品専門商社）。
**顧客・仕入先はすべて架空**。実在企業との取引を示唆する表現は使わない。

- 顧客 8 社（例: 東都モビリティ株式会社、ミナト電機株式会社、北斗テクノロジーズ株式会社、セイワ電子工業株式会社、フロンティアロボティクス株式会社、光和ソリューションズ株式会社、ネオステラデバイス株式会社、アオバインダストリー株式会社）
- 仕入先 5 社（例: アジアンセミコンダクター社、グローバルウェハ社、ユーロシリコン社、サクラ電子部品株式会社、パシフィックメモリ社）
- 商品 12 点（32bit マイコン、IGBT パワーモジュール、MOSFET、温度センサ IC、電源 IC、DDR4 メモリ、車載 SoC、基板対基板コネクタ、イメージセンサ、8bit マイコン、車載 DC-DC、組込みソフトウェアライセンス）。ロット・MOQ・安全在庫・単価を設定
- 在庫 12 件（引当込み、うち 3 商品が不足候補）
- 販売計画: 2026-12 / 2027-01 / 2027-02 の 3 か月分
- 内示: 各計画に対し revision 1〜2。**デモシナリオ**として「ミナト電機 × 32bit マイコン × 2027-01」の内示を rev1=2,000 → rev2=4,500 に増加させる
- 販売注文: 約 50 件（2026-11〜2027-02、各ステータス混在）
- 購買申請: 6 件（`承認待ち` 2・`承認済` 2・`発注済` 1・`却下` 1）。うち 1 件は高額（¥12,000,000 級）で決裁待ち
- 追加シナリオ: 車載 SoC の内示増（高額・決裁要）と、コネクタの内示増（閾値未満・自動承認）で、エージェントの分岐を実演できるようにする

シードは固定値（乱数を使う場合は `random.seed(42)`）。`products` が 0 件のときのみ投入。

---

## 10. ファイル構成と実装順序

```
requirements.txt          # 依存の明示（インストール済みのため実行は任意）
.env                      # DEEPSEEK_API_KEY / DEEPSEEK_BASE_URL / DEEPSEEK_MODEL_NAME / APPROVAL_THRESHOLD
data/nexus.db             # 起動時自動生成（.gitignore 対象外の生成物）
backend/
  __init__.py  main.py  config.py  database.py  models.py  schemas.py  seed.py
  services/__init__.py  analytics.py
  routers/__init__.py  master.py  dashboard.py  plans.py  orders.py  inventory.py  purchase.py  agent.py
  agent/__init__.py  prompt.py  tools.py  runtime.py
frontend/
  index.html  css/styles.css
  js/app.js  js/api.js  js/ui.js  js/agent.js
  js/views/{dashboard,plans,orders,inventory,purchase}.js
```

実装順序（TODO と対応）:
1. 基盤: `config.py` / `database.py` / `models.py` / `schemas.py` / `seed.py` / `main.py`（静的配信・起動処理）
2. 分析ロジック: `services/analytics.py` → 各参照 API とダッシュボード
3. 更新系 API: 販売計画 PATCH、販売注文 POST/PATCH、購買申請 POST/status PATCH
4. フロント共通: `index.html`・`styles.css`・`api.js`・`ui.js`・`app.js`（ルーターとレイアウト）
5. 画面: ダッシュボード → 在庫 → 販売計画 → 販売注文 → 購買申請
6. エージェント: `prompt.py` → `tools.py` → `runtime.py` → `routers/agent.py`（SSE）→ `js/agent.js`
7. 検証・調整（下記）

---

## 11. 前提・決定事項

- 通貨は JPY、金額は整数円。消費税は扱わない
- 在庫は「入出庫なし」の参照のみ。在庫変動はデモでは行わない
- 受注残の対象は `受注` / `出荷待ち` のみ。`キャンセル` は需要から除外
- 不足計算は**商品単位**（全顧客の需要を合算し、共有在庫と入荷予定で手当て）。顧客別内訳は表示用
- 承認閾値は `app_settings.approval_threshold`（初期値 ¥3,000,000）。画面からは変更しない
- エージェントは書込み前に必ず確認を取る（プロンプトで強制。LangGraph の interrupt は使わない）
- 会話履歴はファイル保持（サーバ再起動でも残る）。フロントの「新しい会話」で履歴ファイルを削除して新規スレッド
- API キーは `.env` のみ。ログ・レスポンス・フロントには出さない
- 実在企業名・実取引を示唆する表現は使用しない（すべて架空）
- README 等のドキュメントファイルは作成しない（起動手順は最終回答で案内）

---

## 12. 検証手順

1. **起動**: プロジェクト直下で `python -m uvicorn backend.main:app --port 8000`
   - `GET /api/health` が 200、`model` 名が返る（キーは含まない）
   - `data/nexus.db` が生成され、シードが 1 回だけ実行される（再起動で重複しない）
2. **API 整合性**:
   - `GET /api/sales-plans?month=2027-01` にミナト電機 × 32bit マイコン（計画 2,000）が存在
   - `GET /api/forecast-increases?month=2027-01` に +2,500 の内示増が出る
   - `GET /api/shortages?month=2027-01` の不足数・推奨発注数・金額が §5 の式と一致する
   - `PATCH /api/sales-plans/{id}` で `previous_qty` と `updated_by` が正しく残る
   - `PATCH /api/purchase-requests/{id}/status` で承認/却下が反映される
3. **画面**: ブラウザで `http://127.0.0.1:8000` を開き、5 画面の表示・フィルタ・モーダル・承認操作を確認。コンソールエラーがないこと
4. **エージェント（本命）**:
   - 「内示が増えた商品を確認して」→ 内示増＋不足内訳がストリーミング表示され、ツールチップが出る
   - 続けて「販売計画を更新して購買申請を作って」→ 実行後に計画数量・申請が更新され、画面が自動再読込される
   - 金額が閾値以上のケースで「承認待ち」になり、購買申請画面から承認できる
   - API キー不備時は日本語の `error` イベントで通知され、画面が壊れない
5. **回帰**: サーバ再起動後もデータが残る（SQLite）、シードの二重投入がない

---

## 13. スコープ外

- ユーザー認証・権限管理
- 生産管理・所要量展開（MRP）・入出庫伝票
- 見積書・請求書・与信管理・為替
- 外部システム連携、メール通知、ファイル出力
