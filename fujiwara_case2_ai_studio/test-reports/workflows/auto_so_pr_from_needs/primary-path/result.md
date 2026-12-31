# Workflow Test Result: primary-path

**Status:** PASSED
**Workflow:** AUTO_SO_PR_FROM_NEEDS (DRAFT v94533519)
**Scenario:** sync-plan primary-path
**Test Intent:** Verify the primary workflow path and final output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 7242 ms (sum of node times)
**Test Run Time:** 10892 ms
**Test File:** `test/workflows/auto_so_pr_from_needs/primary-path.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\primary-path\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\primary-path\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\primary-path\result.html`

## Test Intent

**Type:** sync-plan primary-path
**Intent:** Verify the primary workflow path and final output.

## Invocation

**Message:** `関西モビリティシステムズ向けに、CMOSイメージセンサー 8MP を 2500個、高周波コネクタを 12000個、希望納期 2027-02-15 で販売注文を起票してください。在庫が足りない分は購買申請もお願いします。`
**Trigger Type:** chat
**Single Turn:** no

## Final Output

```text
# 販売注文・購買申請 作成結果

## 販売注文

| 項目 | 内容 |
|---|---|
| 注文番号 | SO-20261230-0323 |
| 顧客名 | 関西モビリティシステムズ |
| 顧客コード | C-002 |
| 新規顧客 | いいえ |
| 注文日 | 2026-12-30 |
| 希望納期 | 2027-02-15 |
| 通貨 | JPY |
| 明細件数 | 2件 |
| 小計 | 17,040,000円 |
| 消費税 | 1,704,000円 |
| 合計金額 | 18,744,000円 |
| ステータス | 下書き |

### 販売注文明細

| No | 商品コード | 品名 | 数量 | 単位 | 単価 | 金額 | 引当可能在庫 | 不足数 |
|---:|---|---|---:|---|---:|---:|---:|---:|
| 1 | P-003 | CMOSイメージセンサー 8MP | 2,500 | 個 | 4,800円 | 12,000,000円 | 700 | 1,800 |
| 2 | P-007 | 高周波コネクタ | 12,000 | 個 | 420円 | 5,040,000円 | 7,800 | 4,200 |

在庫不足数は、「今回注文数量 − 引当可能在庫 − 発注残」で算出しています。  
発注残はいずれも0のため、CMOSイメージセンサーは1,800個、高周波コネクタは4,200個が不足しています。

## 購買申請

| 申請番号 | 仕入先名 | 明細（商品コード・品名） | 数量 | 仕入単価 | 金額 | 合計金額 | ステータス |
|---|---|---|---:|---:|---:|---:|---|
| PR-20261230-S001 | 東都セミコンダクター（S-001） | P-003：CMOSイメージセンサー 8MP | 1,800個 | 3,500円 | 6,300,000円 | 6,300,000円 | 下書き |
| PR-20261230-S002 | 上海微電子部品（S-002） | P-007：高周波コネクタ | 4,200個 | 260円 | 1,092,000円 | 1,092,000円 | 下書き |

**購買申請合計：7,392,000円（2件）**

## 次のアクション

販売注文および購買申請はいずれも下書きです。担当者が画面で内容を確認し、確定してください。
```

## Verification Summary

| Verification | Status | Result |
| --- | --- | --- |
| Path assertions | PASSED | 9/9 passed |
| Semantic evaluation | PASSED | 5/5 passed |
| Workflow run checks | PASSED | 1/1 passed |
| Output checks | PASSED | 1/1 passed |


## Path Assertions

| Status | Assertion | Requirement | Node Code | Observed or Failure |
| --- | --- | --- | --- | --- |
| PASS | EXTRACT_NEEDS executes | Must execute | EXTRACT_NEEDS | Executed |
| PASS | MATCH_PRODUCTS executes | Must execute | MATCH_PRODUCTS | Executed |
| PASS | CHECK_NEEDS executes | Must execute | CHECK_NEEDS | Executed |
| PASS | CREATE_SALES_ORDER executes | Must execute | CREATE_SALES_ORDER | Executed |
| PASS | CHECK_SHORTAGE executes | Must execute | CHECK_SHORTAGE | Executed |
| PASS | CREATE_PURCHASE_REQUESTS executes | Must execute | CREATE_PURCHASE_REQUESTS | Executed |
| PASS | REPORT_RESULT executes | Must execute | REPORT_RESULT | Executed |
| PASS | REPORT_ISSUES does not execute | Must not execute | REPORT_ISSUES | Not executed |
| PASS | REPORT_NO_SHORTAGE does not execute | Must not execute | REPORT_NO_SHORTAGE | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `REPORT_RESULT`
**Status:** passed
**Provider:** local
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** 判定基準をすべて満たし、販売注文ドラフト（2明細・下書き）と在庫不足分を仕入先別にまとめた購買申請2件が、不足数の算出根拠と次のアクションを含めて報告されている。数値はテストデータと一致する。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | 販売注文の要約が正しい | 販売注文番号、顧客名（関西モビリティシステムズ）、注文日、希望納期、通貨JPY、明細件数2件、合計金額、ステータスが下書きであることが示されている。 | 注文番号 SO-20261230-xxxx、顧客名 関西モビリティシステムズ（C-002）、注文日 2026-12-30、希望納期 2027-02-15、通貨JPY、明細2件、小計17,040,000円・税1,704,000円・合計18,744,000円、ステータス下書きが示されている。 |
| PASS | 販売注文明細が表で示されている | CMOSイメージセンサー 8MP（2,500個、引当可能在庫700、不足1,800）と高周波コネクタ（12,000個、引当可能在庫7,800、不足4,200）が表形式で示されている。 | 明細表に P-003 2,500個／引当可能在庫700／不足1,800 と P-007 12,000個／引当可能在庫7,800／不足4,200 が示されている。 |
| PASS | 仕入先ごとの購買申請が示されている | 東都セミコンダクター（S-001）と上海微電子部品（S-002）の2件の購買申請ドラフトが、申請番号・数量・仕入単価・金額・下書き状態とともに示されている。 | PR-20261230-S001（東都セミコンダクター、1,800個、3,500円、6,300,000円）と PR-20261230-S002（上海微電子部品、4,200個、260円、1,092,000円）が下書きとして示されている。 |
| PASS | 不足数の根拠が説明されている | 不足数が『今回注文数量 − 引当可能在庫 − 発注残』で算出されたことが説明されている。 | 「不足数は『今回注文数量 − 引当可能在庫 − 発注残』で算出」と明記し、2,500−700−0＝1,800個、12,000−7,800−0＝4,200個の計算式も示されている。 |
| PASS | 次のアクションが示されている | 作成物は下書きであり担当者が確定する必要があることと、次に取るべきアクションが1〜2行で示されている。 | 下書きである旨と画面での確定依頼、仕入先への納期確認という次のアクションが示されている。 |

### Unsupported Claims

None.

## Workflow Run Checks

| Status | Assertion | Check | Expected | Observed or Failure |
| --- | --- | --- | --- | --- |
| PASS | Workflow completed without error | Workflow completed without error | Workflow execution must not finish with error. | Verified |

## Output Checks

| Status | Assertion | Check | Expected | Observed or Failure |
| --- | --- | --- | --- | --- |
| PASS | Final output produced | Final output produced | Workflow execution must produce a final answer. | Verified |


## Runtime Metrics

Workflow time: 7242 ms (sum of node times)
Test run time: 10892 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 2318 | 889 | 3207 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| EXTRACT_NEEDS | 685 | 173 | 858 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |
| REPORT_RESULT | 1633 | 716 | 2349 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 5
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 2 | 2318 | 889 | 1 | 5 | 5 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| EXTRACT_NEEDS | 2035 | 2006 | 1 runtime detail; see JSON report |
| REPORT_RESULT | 5207 | 5174 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna"; "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 685; 1633 |
| outputTokens | 173; 716 |
| inputTokenCount | 2318 |
| outputTokenCount | 889 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-primary-path-3f83179d-9976-47ba-a809-ff66a50ff5b0
**Job ID:** e0a898e2-b4f6-4ac1-a953-06b9c1925a64
**Finish Reason:** stop
**Raw Event Count:** 77

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| EXTRACT_NEEDS | NODE_START, NODE_END | yes | yes |
| MATCH_PRODUCTS | NODE_EXECUTED | yes | yes |
| CHECK_NEEDS | NODE_EXECUTED | yes | yes |
| CREATE_SALES_ORDER | NODE_EXECUTED | yes | yes |
| CHECK_SHORTAGE | NODE_EXECUTED | yes | yes |
| CREATE_PURCHASE_REQUESTS | NODE_EXECUTED | yes | yes |
| REPORT_RESULT | NODE_START, NODE_END | yes | yes |


