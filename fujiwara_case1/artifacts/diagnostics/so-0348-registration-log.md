# SO-0348 登録 実施ログ（dev20）

最終更新: 2026-12-21

## 実装物

`project/fujiwara_case1/so-import-agent/`（Node.js・外部依存なし）

| コマンド | 内容 |
|---|---|
| `node src/cli.mjs validate --file data/so-0348.json` | 帳票データの検証（ネットワーク不要） |
| `node src/cli.mjs preview --file data/so-0348.json` | 検証＋重複チェック＋送信内容表示（書き込みなし） |
| `node src/cli.mjs create-master --file data/so-0348.json --approve` | 得意先・品目の冪等作成 |
| `node src/cli.mjs register --file data/so-0348.json --approve` | ヘッダー＋明細の起票、読み戻し、日本語レポート |
| `node src/cli.mjs readback --order-key <OrderKey>` | 登録結果の読み戻し |

認証は Basic（環境変数 `FUSION_BASIC_USER` / `FUSION_BASIC_PASSWORD`、未設定時は `../basic auth.txt`）。認証情報は出力しない。

## 実施結果

| 項目 | 結果 |
|---|---|
| 検証 | OK（8 行 / 小計 24,491,000 / 税 2,449,100 / 合計 26,940,100） |
| 品目作成 | 8 件作成済み（`NXR-*`、組織 000、クラス Root Item Class、単位 Ea） |
| 得意先作成 | 株式会社アークデバイス（PartyId 300000343853803、PartyNumber NXARK0001、営業プロファイル ACTIVE） |
| 受注ヘッダー | `LEG1:NX-SO-2026-0348` を起票（ステータス `DOO_DRAFT`）※既存得意先 Dixon Industries での技術検証 |
| 受注明細 | 未登録（下記の必須属性が未充足） |

## 未解決の阻害要因

1. 作成した得意先は住所（party site）を持たず `ExistingCustomerFlag=false` のため、Order Hub が `BuyingPartyId` として受け付けない。
   - `child/Address` 追加は 404、`PATCH /accounts/{PartyId}` も 404（CX REST の子リソース契約が未確定）。
2. 明細起票に以下の属性が必要（順に検出）:
   - `SourceTransactionLineId` / `SourceTransactionLineNumber` / `SourceTransactionScheduleId` / `SourceScheduleNumber` / `OrderedUOMCode` → 実装に反映済み
   - `BillToCustomerId` / `BillToSiteUseId` → ヘッダーの bill-to 設定が必要。
3. 事業単位は `France Business Unit`（通貨 EUR）。JPY 受注の可否は未確認。

## bill-to の調査結果（2026-12-27 追記）

CLI は明細8行を `lines` 配列（ヘッダー同時起票）または `child/lines` 逐次起票で送信するところまで実装済み。残る阻害は請求先（bill-to）の解決のみ。

| 試行 | 結果 |
|---|---|
| `billToCustomer: [{PartyId, AddressId}]` | 400 `Too many objects match the primary key [AddressId]` |
| `billToCustomer: [{AddressId, CustomerAccountId}]` | 400 同上（13 住所すべてで再現） |
| 別住所を bill-to に指定 | 400 `Attribute AddressId ... cannot be set`（bill-to は SiteUseId 指定が前提） |
| ship-to と bill-to に同一住所 | 400 同上（PK 重複） |
| 明細の `BillToCustomerId` 直接指定（ヘッダー同時起票） | 400 `Invalid attribute "BillToCustomerId" in the payload` |

- Order Hub の `billToCustomer` 子リソースは `AddressId` が必須属性だが更新不可で、`SiteUseId` による指定が必要。
- `SiteUseId` を返す REST（`partySiteUses` / `customerSiteUses` / `siteUses` / `accounts` の SiteUse 子）はいずれも 404。
- 既存受注 25 件には bill-to が設定されておらず（`child/billToCustomer` が 0 件）、参照できる既存値もない。

対応: `--bill-to-site-use-id <id>` を追加済み。SiteUseId を取得できれば以下で 8 行登録が完了する。

```
node src/cli.mjs register --file data/so-0348.json --approve --bill-to-site-use-id <SiteUseId>
```

## 明細登録のみの検証（2026-12-27 追記）

テンプレート: `OPS:300000128717792`（Dixon Industries / `DOO_DRAFT` / 既存明細 1 行 / USD）

| 試行 | 結果 |
|---|---|
| 明細 8 行を `child/lines` へ追記 | 400 `doesn't include a value for the BillToCustomerId attribute`（8 行すべて） |
| 明細に `BillToCustomerId` / `BillToSiteUseId` を直接指定 | 400 `Invalid attribute "BillToCustomerId" in the payload` |
| 明細の子リソース `billToCustomer` / `shipToCustomer`（AddressId のみ） | 400 応答本文 `null`（サーバ内部エラー、詳細なし） |
| 同（SiteUseId / SiteId を併記） | 400 応答本文 `null`（同上） |

- 明細 VO の子リソースに `billToCustomer`（必須: `AddressId`）と `shipToCustomer`（必須: `AddressId`）が存在することは describe で確認。
- 既存受注 300 件のうち 60 件を調査し、`child/billToCustomer` が値を返したものは **0 件**。UI 作成の `OPS:` 受注でも bill-to 子リソースは 0 件（ship-to のみ取得可）。
- 検証後、テンプレート受注の明細数は 1 行のまま（意図しない追記なし）。

結論: この pod では明細の bill-to サイト利用（`SiteUseId`）を解決できず、REST からの明細登録は完了できない。実装は「明細に bill-to / ship-to 子リソースを付与して 8 行送信」まで対応済みで、`SiteUseId`（および `shipToSiteId`）が判明すれば即実行可能な状態。



## 次の対応（案）

- A: Fusion UI で得意先の住所・営業プロファイルを整備し、`register` を再実行。
- B: ヘッダーの bill-to（`billToCustomer`）設定方法を確定させ、明細の `BillToSiteUseId` を解決。
- C: 既存デモ得意先（Dixon Industries）＋既存 bill-to を持つ受注をテンプレートに、明細登録のみを検証。

## Fusion 参照データでのテスト登録（2026-12-27 追記）

既存受注をテンプレートに、登録可能な販売注文を作成して CLI の import 可否を検証した。

### 参照元（テンプレート受注）

`OPS:SNPO-261223-1`（UI 作成 / Supremo US Business Unit / Sykes Gym / USD / `DOO_DRAFT`）

| 項目 | 参照値 |
|---|---|
| 事業単位 | Supremo US Business Unit（`300000180010546`） |
| 得意先 | Sykes Gym（PartyNumber `22108` / PartyId `100000471905962` / 営業プロファイル `282468` ACTIVE） |
| bill-to | CustomerAccountId `300000180483114` / SiteUseId `300000180483118`（住所 144 Fisk Road, Rockford, IL 61105） |
| ship-to | SiteId `300000180483116` |
| 品目 | `FIT3205`（2 × 1,400）/ `FIT2000`（4 × 700）、単位 `ECH`（Each） |
| 価格表 | Commercial Fitness（`300000180482806`） |
| 価格戦略 | Fitness Center（`300000180482864`）/ セグメント `SPFC1` |
| 明細種別 | `ORA_BUY` / `ORDER` |

### 作成したテスト注文

`so-import-agent/data/so-import-test-001.json`（`NX-SO-2027-0003` / 2 行 / 合計 5,600 USD）

### 検証結果

| 試行 | 結果 |
|---|---|
| bill-to 子リソース（SiteUseId + CustomerAccountId） | **OK**（従来の `Too many objects match` は解消） |
| ship-to 子リソース（PartyId + SiteId） | **OK**（`AddressId` 不要） |
| ヘッダー + 明細の同時起票（単位 `ECH`） | 明細 400 `FOM-4515095` 価格付け不可（charge なし） |
| 単位 `Ea` に変更 | 400 `OrderedUOMCode の値 Ea は不正`（この BU の正しい単位は `ECH`） |
| 明細に `UnitListPrice` / `TransactionLineTypeCode` を追加 | 変化なし（400 `FOM-4515095`） |
| ヘッダーに `PricingStrategyId` + `PricingSegmentCode` を追加 | 変化なし（400 `FOM-4515095`） |
| **ヘッダーに `FreezePriceFlag: false` を追加** | **OK（明細 2 行起票・価格付け成功）** |

### 原因

外部システム（`SourceTransactionSystem=LEG1`）で起票すると `FreezePriceFlag` が既定で `true` になり、価格表の charge を解決できず明細が拒否される。UI 起票（`OPS`）は `false` で作成されるため差異が出ていた。`FreezePriceFlag: false` を明示すると `Commercial Fitness` の価格で明細が登録される。

### 登録結果

| 項目 | 値 |
|---|---|
| 受注キー | `LEG1:NX-SO-2027-0003` |
| ステータス | `OPEN` |
| 明細 | 2 行（FIT3205 ×2 / 1,400、FIT2000 ×4 / 700、いずれも `Commercial Fitness` で価格付け） |
| bill-to / ship-to | SiteUseId `300000180483118` / SiteId `300000180483116` |
| 読み戻し | 明細 2 件・警告なし |

- 失敗試行で生じた空の下書き `LEG1:NX-SO-2027-0001` は削除済み。`LEG1:NX-SO-2027-0002` はユーザー指示により残置（明細 0 行の下書き）。

### CLI の変更点

- ヘッダー: `billToCustomer`（`SiteUseId` + `CustomerAccountId`）、`shipToCustomer`（`PartyId` + `SiteId`）、`PricingStrategyId`、`PricingSegmentCode`、`FreezePriceFlag` に対応。
- 明細: `billToCustomer`（`SiteUseId`）、`UnitListPrice`、`TransactionLineTypeCode`（既定 `ORA_BUY`）、`TransactionCategoryCode`（既定 `ORDER`）を送信。
- `--append-lines`: 既存の同一番号受注（下書き）へ明細のみ追記。
- 価格付けエラー（`FOM-*` / `can't price`）では明細なしヘッダーを作らないように変更（空下書きの発生防止）。
- 追加オプション: `--ship-to-site-id`、`--bill-to-customer-account-id`、`--pricing-strategy-id`、`--pricing-segment-code`。

## 販売注文書 PDF（2026-12-27 追記）

登録済みテスト注文を日本語帳票 PDF（A4 1 ページ）に変換した。

| 項目 | 値 |
|---|---|
| 出力 | `project/fujiwara_case1/artifacts/documents/sales-order-NX-SO-2027-0003.pdf` |
| 生成スクリプト | `pillars/scm/order-management/orders/import-sales-orders-rest/scripts/render_sales_order_pdf.py` |
| 入力 | `project/fujiwara_case1/so-import-agent/data/so-import-test-001.json` |
| フォント | Yu Gothic（Windows）。日本語フォントは自動探索、無い場合は明示エラー |

- JSON に `header.customerAddressLines` / `header.customerNumber` / `header.businessUnitName` / `registration` を追加し、PDF は JSON から再生成できるようにした。
- 帳票には受注番号・Fusion 受注キー・ステータス・得意先・請求先/出荷先（SiteUseId/SiteId）・明細・小計/税/合計・登録情報を表示する。

## FSCR スキル化（2026-12-27 追記）

CLI を再利用可能な FSCR スキルとして追加した。

| 項目 | 値 |
|---|---|
| スキル | `pillars/scm/order-management/orders/import-sales-orders-rest/SKILL.md` |
| スキル ID | `scm.order-management.orders.import-sales-orders-rest`（layer: pillar / pillar: SCM / type: import / execution_mode: hybrid） |
| CLI | `.../scripts/so-import-agent/`（Node.js 20+、依存なし） |
| PDF | `.../scripts/render_sales_order_pdf.py` |
| 参照資料 | `references/payload-rules.md`、`references/troubleshooting.md` |

- マニフェストは `schemas/skill-manifest.schema.json` で検証済み（`jsonschema.validate` OK）。
- スキル版 CLI は `FUSION_HOST` を必須化（既定ホストを持たない）。認証は環境変数または `FUSION_BASIC_AUTH_FILE`（リポジトリ外）。
- 品目の作成組織は `FUSION_ITEM_ORGANIZATION_ID` で指定（環境依存値のハードコードを排除）。
- Basic 認証で外部エージェントから直接 Order Hub を呼ぶ構成のため、OAuth の core 認証サービスは使用しない。認証情報・トークンはスキル内に保存しない。

## 関連データ図 SVG（2026-12-27 追記）

登録済み販売注文の関連データを SVG 図にした。

| 項目 | 値 |
|---|---|
| 出力 | `project/fujiwara_case1/artifacts/documents/sales-order-NX-SO-2027-0003-data-diagram.svg` |
| 内容 | 受注ヘッダー（HeaderId 300000343901204 / OPEN）、明細 2 行（LineId・ProductId・ECH・金額）、得意先（PartyId 100000471905962 / 22108）、請求先（CustomerAccountId 300000180483114 / SiteUseId 300000180483118 / AddressId 300000343901206）、出荷先（SiteId 300000180483116 / AddressId 300000343901205）、価格戦略（Fitness Center / SPFC1）、価格表（Commercial Fitness）、品目マスタ（主単位 Ea）、在庫組織（000） |
| 検証 | XML パース OK、Chrome ヘッドレスで描画確認済み（文字の重なり・はみ出しなし） |

## Codex エージェント対応 Phase 1（2026-12-28 追記）

`so-import-agent` を Codex から呼び出せるよう、CLI の入出力契約を機械可読化した。

| 変更 | 内容 |
|---|---|
| `package.json` | `bin`（`so-import`）、`engines: node>=20`、`scripts`（validate/preview/register/readback）を追加 |
| `src/config.mjs` | `FUSION_HOST` を必須化（既定ホスト削除）。認証は env または `FUSION_BASIC_AUTH_FILE`（既定は cwd、リポジトリ内なら警告）。`FUSION_TIMEOUT_MS`・`FUSION_ITEM_ORGANIZATION_ID` を追加 |
| `src/cli.mjs` | `--json` 時は標準出力を JSON のみに限定（人間向け文言は stderr）。`--out`・`--quiet`・`--dry-run`・`--file -`（stdin）を追加。`--file` を必須化し cwd 基準に変更。エラーを `{status, failureClass, message, nextAction}` で統一 |
| `src/fusion-client.mjs` | `AbortSignal.timeout` によるリクエストタイムアウト |
| `src/register.mjs` | `readback --json` に明細サマリ（品目・数量・単価・金額・価格表・ステータス）を追加 |
| `src/master-data.mjs` | 品目組織 ID のハードコードを廃止（`FUSION_ITEM_ORGANIZATION_ID`） |
| 新規 `AGENTS.md` | Codex 用の作業手順・承認ルール・禁止事項・出力契約・失敗時ヒント |

終了コード: 0 成功/プレビュー、1 入力・設定、2 業務エラー/重複、3 部分成功、4 認証、5 通信/タイムアウト、6 承認不足。

検証結果（dev20 / Basic 認証）:

| ケース | 結果 |
|---|---|
| `validate --json` | exit 0、stdout は JSON のみ |
| `preview --json`（既登録 `NX-SO-2027-0003`） | exit 2 / status `duplicate`、stdout は JSON のみ |
| `readback --json` | exit 0、`lineCount=2`、明細サマリ取得 |
| `register`（`--approve` なし） | exit 6 / `approvalRequired=true`、書き込みなし |
| `register --dry-run` | exit 0 / status `preview` |
| `FUSION_HOST` 未設定 | exit 1 / `failureClass: configuration` |
| `--json --out` | 結果ファイル出力＋stdout に要約のみ |

- スキル版 `pillars/.../import-sales-orders-rest/scripts/so-import-agent` は同一ロジックだが Phase 1 の契約変更（`--out` 等）は未反映。必要時に同期する。

## PDF 取込（NX-SO-2027-0004 / 2026-12-30 追記）

アップロードされた `sales-order-NX-SO-2027-0003.pdf` を取込み対象として検証したが、同一注文番号（`LEG1:NX-SO-2027-0003`）が dev20 に登録済み（`OPEN`）のため重複で停止。ユーザー承認のもと、同一内容を新番号 `NX-SO-2027-0004` で起票した。

| 項目 | 値 |
|---|---|
| 入力 JSON | `project/fujiwara_case1/so-import-agent/data/so-import-NX-SO-2027-0004.json` |
| 検証 | OK（2 行 / 小計 5,600 / 税 0 / 合計 5,600 USD） |
| 重複チェック | 0003 は登録済み（重複）、0004 は重複なし |
| 登録 | `POST salesOrdersForOrderHub` 201 → `LEG1:NX-SO-2027-0004`（`OPEN`） |
| 明細 | 2 行起票成功（失敗 0）、`Commercial Fitness` で価格付け |
| 読み戻し | `Status=OPEN` / `lineCount=2` / FIT3205 2×1,400、FIT2000 4×700 |
| 帳票 | `project/fujiwara_case1/artifacts/documents/sales-order-NX-SO-2027-0004.pdf` |

- 変更点は `sourceOrderNumber`（0004）と `documentDate`（2026-12-30）のみ。マスタ識別子（得意先・請求先・出荷先・価格戦略・価格表・単位 `ECH`）は参照受注 `OPS:SNPO-261223-1` 由来の値をそのまま使用。
- `FreezePriceFlag: false` を明示（未設定だと `FOM-4515095` で明細が拒否される既知事象を回避）。
- 実行結果: `.run/preview-0004.json` / `.run/register-0004.json`。





