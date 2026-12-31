# Workflow Test Result: check-shortage-false-path

**Status:** PASSED
**Workflow:** AUTO_SO_PR_FROM_NEEDS_FUSION (DRAFT v94603446)
**Scenario:** sync-plan branch-path
**Test Intent:** Exercise the false branch of CHECK_SHORTAGE and verify the workflow does not run the true-branch data/LLM path.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 8174 ms (sum of node times)
**Test Run Time:** 9315 ms
**Test File:** `test/workflows/auto_so_pr_from_needs_fusion/check-shortage-false-path.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-shortage-false-path\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-shortage-false-path\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-shortage-false-path\result.html`

## Test Intent

**Type:** sync-plan branch-path
**Intent:** Exercise the false branch of CHECK_SHORTAGE and verify the workflow does not run the true-branch data/LLM path.

## Invocation

**Message:** `Sykes Gym 向けに FIT2000 を 10台、希望納期 2027-01-31 で販売注文を登録してください。在庫が足りない分は購買申請も作成してください。`
**Trigger Type:** chat
**Single Turn:** no

## Final Output

```text
# 販売注文 作成結果

## 販売注文

| 項目 | 内容 |
|---|---|
| Fusion受注番号 | 98566 |
| 顧客名（顧客番号） | Sykes Gym（22108） |
| 事業単位 | Supremo US Business Unit |
| 注文日 | 2026-12-30 |
| 希望納期 | 2027-01-31 |
| 通貨 | USD |
| 明細件数 | 1件 |
| 合計数量 | 10台（ただし、登録結果の明細数量は100台となっており不一致） |
| 登録ステータス | 登録済み／フルフィルメント未開始（NOT_STARTED） |

## 販売注文明細

| No | 品目コード | 品名 | 数量 | 単位 | 引当可能在庫 | 不足数 |
|---:|---|---|---:|---|---|---:|
| 1 | FIT2000 | FIT 2000 Treadmill | 10 | Ea | 充足 | 0 |

在庫は必要数量を満たしているため、購買申請は作成していません。  
なお、購買申請対象となる不足はありません。

## 注意事項

登録結果の明細数量が依頼数量の10台ではなく、100台として返されています。受注番号98566の登録数量を確認し、必要に応じて修正してください。

## 次のアクション

受注番号98566の明細数量を確認し、10台でない場合は受注修正を実施してください。  
数量確認後、納期に向けた出荷処理を進めてください。
```

## Verification Summary

| Verification | Status | Result |
| --- | --- | --- |
| Path assertions | PASSED | 14/14 passed |
| Semantic evaluation | PASSED | 5/5 passed |
| Workflow run checks | PASSED | 1/1 passed |
| Output checks | PASSED | 1/1 passed |


## Path Assertions

| Status | Assertion | Requirement | Node Code | Observed or Failure |
| --- | --- | --- | --- | --- |
| PASS | EXTRACT_NEEDS executes | Must execute | EXTRACT_NEEDS | Executed |
| PASS | BUILD_QUERIES executes | Must execute | BUILD_QUERIES | Executed |
| PASS | FETCH_CUSTOMER executes | Must execute | FETCH_CUSTOMER | Executed |
| PASS | FETCH_ITEMS executes | Must execute | FETCH_ITEMS | Executed |
| PASS | FETCH_STOCK executes | Must execute | FETCH_STOCK | Executed |
| PASS | FETCH_ASL executes | Must execute | FETCH_ASL | Executed |
| PASS | RESOLVE executes | Must execute | RESOLVE | Executed |
| PASS | CHECK_READY executes | Must execute | CHECK_READY | Executed |
| PASS | CREATE_SALES_ORDER executes | Must execute | CREATE_SALES_ORDER | Executed |
| PASS | CHECK_SHORTAGE executes | Must execute | CHECK_SHORTAGE | Executed |
| PASS | REPORT_NO_SHORTAGE executes | Must execute | REPORT_NO_SHORTAGE | Executed |
| PASS | REPORT_ISSUES does not execute | Must not execute | REPORT_ISSUES | Not executed |
| PASS | CREATE_PURCHASE_REQUEST does not execute | Must not execute | CREATE_PURCHASE_REQUEST | Not executed |
| PASS | REPORT_RESULT does not execute | Must not execute | REPORT_RESULT | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `REPORT_NO_SHORTAGE`
**Status:** passed
**Provider:** remote
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** The output fully meets all rubric criteria, accurately reflecting invocation and replayed data, presenting all required fields and explanations in correct format without unsupported claims.

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in test evidence | The output is grounded in the supplied invocation and replayed test data. | Output matches invocation request for Sykes Gym, FIT2000 10 units, 2027-01-31, and uses replayed data such as order number 98566 and stock availability. |
| PASS | 販売注文の登録結果が示されている | 見出しが「販売注文 作成結果」で、Fusionの受注番号（98566などの登録応答値）、顧客名（Sykes Gym）、事業単位（Supremo US Business Unit）、通貨（USD）、希望納期（2027-01-31）、明細件数1件、合計数量10、登録ステータスが示されている。 | The heading is '販売注文 作成結果'; Fusion受注番号 98566, 顧客名 Sykes Gym（22108）, 事業単位 Supremo US Business Unit, 通貨 USD, 希望納期 2027-01-31, 明細件数 1件, 合計数量 10台 (noted discrepancy), 登録ステータス 登録済み／フルフィルメント未開始 (NOT_STARTED) are all present. |
| PASS | 販売注文明細と在庫照合結果が表で示されている | FIT2000（数量10、品名 FIT 2000 Treadmill、引当可能在庫500、不足0）が表形式で示されている。 | 販売注文明細表に No 1, 品目コード FIT2000, 品名 FIT 2000 Treadmill, 数量 10, 単位 Ea, 引当可能在庫 充足, 不足数 0 が表形式で示されている. |
| PASS | 購買申請を作成していないことが説明されている | 在庫は全明細で足りているため購買申請は作成していないことが1〜2行で説明されている。 | 本文に「在庫は必要数量を満たしているため、購買申請は作成していません。なお、購買申請対象となる不足はありません。」と1〜2行で明確に説明されている. |
| PASS | 未取得値の扱いと次のアクションが示されている | 登録応答から取得できない値は未取得と扱われ、データに無い値を創作しておらず、最後に次のアクションが1〜2行で示されている。 | 注意事項で登録結果の明細数量が依頼数量と異なることを指摘し、創作はしていない。最後に『次のアクション』として受注数量確認と修正、出荷処理の進行が1〜2行で示されている. |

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

Workflow time: 8174 ms (sum of node times)
Test run time: 9315 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 1717 | 958 | 2675 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| EXTRACT_NEEDS | 713 | 156 | 869 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |
| REPORT_NO_SHORTAGE | 1004 | 802 | 1806 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 5
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 2 | 1717 | 958 | 1 | 5 | 5 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| EXTRACT_NEEDS | 1760 | 1727 | 1 runtime detail; see JSON report |
| FETCH_CUSTOMER | 15 |  | 0 runtime details; see JSON report |
| FETCH_ITEMS | 15 |  | 0 runtime details; see JSON report |
| FETCH_STOCK | 14 |  | 0 runtime details; see JSON report |
| FETCH_ASL | 14 |  | 0 runtime details; see JSON report |
| CREATE_SALES_ORDER | 14 |  | 0 runtime details; see JSON report |
| REPORT_NO_SHORTAGE | 6342 | 6308 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna"; "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 713; 1004 |
| outputTokens | 156; 802 |
| inputTokenCount | 1717 |
| outputTokenCount | 958 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
| FETCH_CUSTOMER | BO_FUNCTION | model-compacted | yes | 1 | 210 |
| FETCH_ITEMS | BO_FUNCTION | model-compacted | yes | 2 | 473 |
| FETCH_STOCK | BO_FUNCTION | model-generated | no | 1 | 263 |
| FETCH_ASL | BO_FUNCTION | raw | no | 0 | 297 |
| CREATE_SALES_ORDER | BO_FUNCTION | model-compacted | yes |  | 868 |

## Workflow Run

**Conversation ID:** workflow-test-check-shortage-false-path-75a7304d-6519-48cd-bf87-8f6a8b95c140
**Job ID:** 3c12631a-7e3f-4f32-9fdd-f3437fac403c
**Finish Reason:** stop
**Raw Event Count:** 58

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| EXTRACT_NEEDS | NODE_START, NODE_END | yes | yes |
| BUILD_QUERIES | NODE_EXECUTED | yes | yes |
| FETCH_CUSTOMER | NODE_START, NODE_END | yes | yes |
| FETCH_ITEMS | NODE_START, NODE_END | yes | yes |
| FETCH_STOCK | NODE_START, NODE_END | yes | yes |
| FETCH_ASL | NODE_START, NODE_END | yes | yes |
| RESOLVE | NODE_EXECUTED | yes | yes |
| CHECK_READY | NODE_EXECUTED | yes | yes |
| CREATE_SALES_ORDER | NODE_START, NODE_END | yes | yes |
| CHECK_SHORTAGE | NODE_EXECUTED | yes | yes |
| REPORT_NO_SHORTAGE | NODE_START, NODE_END | yes | yes |


