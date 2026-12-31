# Workflow Test Result: primary-path

**Status:** PASSED
**Workflow:** AUTO_SO_PR_FROM_NEEDS_FUSION (DRAFT v94603446)
**Scenario:** sync-plan primary-path
**Test Intent:** Record representative environment data once, replay it from the test file, and verify the primary workflow path and final output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 9417 ms (sum of node times)
**Test Run Time:** 12363 ms
**Test File:** `test/workflows/auto_so_pr_from_needs_fusion/primary-path.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\primary-path\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\primary-path\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\primary-path\result.html`

## Test Intent

**Type:** sync-plan primary-path
**Intent:** Record representative environment data once, replay it from the test file, and verify the primary workflow path and final output.

## Invocation

**Message:** `Sykes Gym 向けに FIT2000 を 100台、希望納期 2027-01-31 で販売注文を登録してください。在庫が足りない分は購買申請も作成してください。`
**Trigger Type:** chat
**Single Turn:** no

## Final Output

```text
# 販売注文・購買申請 作成結果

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
| 合計数量 | 100 Ea |
| 登録ステータス | 登録済み（明細ステータス：NOT_STARTED） |

### 販売注文明細

| No | 品目コード | 品名 | 数量 | 単位 | 引当可能在庫 | 不足数 |
|---:|---|---|---:|---|---:|---:|
| 1 | FIT2000 | FIT 2000 Treadmill | 100 | Ea | 41 | 59 |

不足数は、今回注文数量から引当可能在庫を差し引いて算出しています。

## 購買申請

| 項目 | 内容 |
|---|---|
| Fusion申請番号 | 381718 |
| 作成者 | Laura Petrova |
| 購買事業単位 | Supremo US Business Unit |
| 見積合計金額 | 106,200 USD |
| ステータス | Incomplete（未完了） |

### 購買申請明細

| 品目コード | 品名 | 不足数量 | 品目定価 | 通貨 | 仕入先名 |
|---|---|---:|---:|---|---|
| FIT2000 | FIT 2000 Treadmill | 59 | 1,800 | USD | 未設定 |

## 注意事項

- 品目 FIT2000 は、Supremo US Business Unit の購買先（ASL）に登録されていないため、仕入先未設定で購買申請を作成しています。
- 購買申請は登録されていますが、ステータスは「Incomplete（未完了）」です。また、購買申請の説明に記載された販売注文番号が、登録済み受注番号と一致していません。

## 次のアクション

購買申請 381718 の仕入先、内容および関連販売注文番号を確認し、申請を完成・承認可能な状態にしてください。
```

## Verification Summary

| Verification | Status | Result |
| --- | --- | --- |
| Path assertions | PASSED | 14/14 passed |
| Semantic evaluation | PASSED | 6/6 passed |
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
| PASS | CREATE_PURCHASE_REQUEST executes | Must execute | CREATE_PURCHASE_REQUEST | Executed |
| PASS | REPORT_RESULT executes | Must execute | REPORT_RESULT | Executed |
| PASS | REPORT_ISSUES does not execute | Must not execute | REPORT_ISSUES | Not executed |
| PASS | REPORT_NO_SHORTAGE does not execute | Must not execute | REPORT_NO_SHORTAGE | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `REPORT_RESULT`
**Status:** passed
**Provider:** remote
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** The output fully meets all rubric criteria, accurately reflecting invocation input and replayed data with clear tables, explanations, warnings, and next steps.

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in test evidence | The output is grounded in the supplied invocation and replayed test data. | Output matches invocation request for Sykes Gym, FIT2000 100 units, required date 2027-01-31, and uses replayed runtime data including sales order and purchase request details. |
| PASS | 販売注文の登録結果が示されている | Fusionの受注番号（登録応答のOrderNumberやOrderKeyなど）、顧客名（Sykes Gym）、事業単位（Supremo US Business Unit）、通貨（USD）、希望納期（2027-01-31）、明細件数1件、合計数量100、登録ステータスが示されている。 | Sales order section shows OrderNumber 98566, customer Sykes Gym (22108), business unit Supremo US Business Unit, currency USD, required date 2027-01-31, 1 line item, total quantity 100 Ea, and registration status '登録済み（明細ステータス：NOT_STARTED）'. |
| PASS | 販売注文明細と在庫照合結果が表で示されている | FIT2000（数量100、品名 FIT 2000 Treadmill、引当可能在庫41、不足59）が表形式で示されている。 | Sales order line table includes FIT2000, quantity 100, item name 'FIT 2000 Treadmill', available stock 41, shortage 59, all in a table format. |
| PASS | 購買申請の登録結果が示されている | Fusionの購買申請番号（登録応答のRequisitionなどの値）、購買事業単位（Supremo US Business Unit）、明細（FIT2000 不足59、品目定価1800、通貨USD）が示されている。 | Purchase request section shows Requisition number 381718, preparer Laura Petrova, purchasing BU Supremo US Business Unit, estimated amount 106,200 USD, status Incomplete, and line item FIT2000 shortage 59, price 1800, currency USD, supplier '未設定'. |
| PASS | 不足数の根拠と仕入先未登録の注意が示されている | 不足数（59）が今回注文数量100と引当可能在庫41の差で算出されたことが説明され、FIT2000はSupremo US Business Unitの購買先（ASL）に登録がないため仕入先未設定で購買申請を作成した旨の注意が示されている。 | Explanation states shortage 59 calculated as order quantity 100 minus available stock 41. Attention notes mention FIT2000 is not registered in Supremo US Business Unit's ASL, so purchase request created with supplier unset. |
| PASS | 未取得値の扱いと次のアクションが示されている | 登録応答から取得できない値は未取得と扱われ、データに無い値を創作しておらず、最後に次のアクションが1〜2行で示されている。 | No fabricated data detected; all values correspond to registration responses or warnings. Next action is clearly stated in 1-2 lines advising to verify purchase request supplier, contents, and related sales order number. |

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

Workflow time: 9417 ms (sum of node times)
Test run time: 12363 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 2450 | 1162 | 3612 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| EXTRACT_NEEDS | 713 | 266 | 979 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |
| REPORT_RESULT | 1737 | 896 | 2633 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 5
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 2 | 2450 | 1162 | 1 | 5 | 5 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| EXTRACT_NEEDS | 2713 | 2665 | 1 runtime detail; see JSON report |
| FETCH_CUSTOMER | 13 |  | 0 runtime details; see JSON report |
| FETCH_ITEMS | 12 |  | 0 runtime details; see JSON report |
| FETCH_STOCK | 95 |  | 0 runtime details; see JSON report |
| FETCH_ASL | 19 |  | 0 runtime details; see JSON report |
| CREATE_SALES_ORDER | 14 |  | 0 runtime details; see JSON report |
| CREATE_PURCHASE_REQUEST | 14 |  | 0 runtime details; see JSON report |
| REPORT_RESULT | 6537 | 6504 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna"; "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 713; 1737 |
| outputTokens | 266; 896 |
| inputTokenCount | 2450 |
| outputTokenCount | 1162 |

## Test Data

Capture policy: record-now

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
| FETCH_CUSTOMER | BO_FUNCTION | model-compacted | yes | 1 | 210 |
| FETCH_ITEMS | BO_FUNCTION | model-compacted | yes | 2 | 473 |
| FETCH_STOCK | BO_FUNCTION | raw | no | 1 | 506 |
| FETCH_ASL | BO_FUNCTION | raw | no | 0 | 297 |
| CREATE_SALES_ORDER | BO_FUNCTION | model-compacted | yes |  | 868 |
| CREATE_PURCHASE_REQUEST | BO_FUNCTION | model-compacted | yes |  | 1171 |

## Workflow Run

**Conversation ID:** workflow-test-primary-path-86642570-be6a-4313-8748-d4591ce70332
**Job ID:** bb984226-9a38-40d3-8d83-f0f941680ff7
**Finish Reason:** stop
**Raw Event Count:** 76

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
| CREATE_PURCHASE_REQUEST | NODE_START, NODE_END | yes | yes |
| REPORT_RESULT | NODE_START, NODE_END | yes | yes |


