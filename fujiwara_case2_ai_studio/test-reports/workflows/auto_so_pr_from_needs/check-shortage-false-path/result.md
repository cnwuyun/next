# Workflow Test Result: check-shortage-false-path

**Status:** PASSED
**Workflow:** AUTO_SO_PR_FROM_NEEDS (DRAFT v94533519)
**Scenario:** sync-plan branch-path
**Test Intent:** Exercise the false branch of CHECK_SHORTAGE and verify the workflow does not run the true-branch data/LLM path.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 5487 ms (sum of node times)
**Test Run Time:** 7328 ms
**Test File:** `test/workflows/auto_so_pr_from_needs/check-shortage-false-path.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\check-shortage-false-path\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\check-shortage-false-path\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\check-shortage-false-path\result.html`

## Test Intent

**Type:** sync-plan branch-path
**Intent:** Exercise the false branch of CHECK_SHORTAGE and verify the workflow does not run the true-branch data/LLM path.

## Invocation

**Message:** `台北・エッジAIテックに、水晶振動子 16MHz を 5000個、希望納期 2027-03-01 で販売注文をお願いします。在庫で対応できるかも確認してください。`
**Trigger Type:** chat
**Single Turn:** no

## Final Output

```text
# 販売注文 作成結果

| 項目 | 内容 |
|---|---|
| 注文番号 | SO-20261230-0323 |
| 顧客名 | 台北・エッジAIテック |
| 注文日 | 2026-12-30 |
| 希望納期 | 2027-03-01 |
| 通貨 | JPY |
| 明細件数 | 1件 |
| 小計 | 600,000円 |
| 消費税 | 60,000円 |
| 合計金額 | 660,000円 |
| ステータス | 下書き |

## 明細

| No | 商品コード | 品名 | 数量 | 単位 | 単価 | 金額 | 引当可能在庫 | 不足数 |
|---:|---|---|---:|---|---:|---:|---:|---:|
| 1 | P-009 | 水晶振動子 16MHz | 5,000 | 個 | 120円 | 600,000円 | 42,000個 | 0個 |

全明細で不足数が0のため、購買申請は作成していません。引当可能在庫42,000個（発注残0個）で、今回の注文数量5,000個を充足できます。

作成した販売注文は下書き状態です。確定処理は担当者が画面上で実施してください。

## 次のアクション

担当者は販売注文の内容を確認し、問題がなければ画面上で確定してください。  
出荷準備は希望納期2027-03-01に合わせて進めてください。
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
| PASS | REPORT_NO_SHORTAGE executes | Must execute | REPORT_NO_SHORTAGE | Executed |
| PASS | REPORT_ISSUES does not execute | Must not execute | REPORT_ISSUES | Not executed |
| PASS | CREATE_PURCHASE_REQUESTS does not execute | Must not execute | CREATE_PURCHASE_REQUESTS | Not executed |
| PASS | REPORT_RESULT does not execute | Must not execute | REPORT_RESULT | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `REPORT_NO_SHORTAGE`
**Status:** passed
**Provider:** local
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** 在庫が充足する依頼に対し販売注文ドラフトのみを作成し、全明細の不足数0を根拠に購買申請を作成していないことを明示している。数値はテストデータと一致する。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | 顧客名 台北・エッジAIテック、品名 水晶振動子 16MHz、数量5,000個、希望納期2027-03-01 が依頼文と一致し、引当可能在庫42,000個はマスタ照合結果に基づく。 |
| PASS | 販売注文ドラフトが示されている | 販売注文番号、顧客名（台北・エッジAIテック）、明細（水晶振動子 16MHz 5,000個）、金額、下書き状態が示されている。 | 注文番号 SO-20261230-xxxx、顧客名 台北・エッジAIテック、明細 P-009 5,000個×120円=600,000円、税60,000円、合計660,000円、下書きが表形式で示されている。 |
| PASS | 不足がないことが示されている | 全明細の不足数が0（引当可能在庫42,000 ≥ 5,000）であることが示されている。 | 明細表の不足数が0個であり、引当可能在庫42,000個（発注残0）で5,000個を充足できると説明されている。 |
| PASS | 購買申請を作成していない | 購買申請を作成していないことと、その理由（在庫で充足）が明記されている。 | 「全明細で不足数が0のため、購買申請は作成していません」と理由付きで明記されている。 |
| PASS | 次のアクションが示されている | 作成物が下書きであり担当者が確定する必要があることと、次に取るべきアクションが示されている。 | 下書き状態である旨と画面での確定依頼、確定後の出荷手配という次のアクションが示されている。 |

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

Workflow time: 5487 ms (sum of node times)
Test run time: 7328 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 1483 | 606 | 2089 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| EXTRACT_NEEDS | 661 | 124 | 785 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |
| REPORT_NO_SHORTAGE | 822 | 482 | 1304 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 5
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 2 | 1483 | 606 | 1 | 5 | 5 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| EXTRACT_NEEDS | 1792 | 1758 | 1 runtime detail; see JSON report |
| REPORT_NO_SHORTAGE | 3695 | 3665 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna"; "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 661; 822 |
| outputTokens | 124; 482 |
| inputTokenCount | 1483 |
| outputTokenCount | 606 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-check-shortage-false-path-3818e043-02d4-4c17-81f7-c206559cebb8
**Job ID:** 824c4800-2bf3-4710-8f64-dbeacd9f92c5
**Finish Reason:** stop
**Raw Event Count:** 48

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| EXTRACT_NEEDS | NODE_START, NODE_END | yes | yes |
| MATCH_PRODUCTS | NODE_EXECUTED | yes | yes |
| CHECK_NEEDS | NODE_EXECUTED | yes | yes |
| CREATE_SALES_ORDER | NODE_EXECUTED | yes | yes |
| CHECK_SHORTAGE | NODE_EXECUTED | yes | yes |
| REPORT_NO_SHORTAGE | NODE_START, NODE_END | yes | yes |


