# Workflow Test Result: check-ready-false-path

**Status:** PASSED
**Workflow:** AUTO_SO_PR_FROM_NEEDS_FUSION (DRAFT v94603446)
**Scenario:** sync-plan branch-path
**Test Intent:** Exercise the false branch of CHECK_READY and verify the workflow does not run the true-branch data/LLM path.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 5669 ms (sum of node times)
**Test Run Time:** 7192 ms
**Test File:** `test/workflows/auto_so_pr_from_needs_fusion/check-ready-false-path.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-ready-false-path\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-ready-false-path\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-ready-false-path\result.html`

## Test Intent

**Type:** sync-plan branch-path
**Intent:** Exercise the false branch of CHECK_READY and verify the workflow does not run the true-branch data/LLM path.

## Invocation

**Message:** `Acme Fitness 向けに FIT2000 を 10台、希望納期 2027-01-31 で販売注文を登録してください。在庫が足りない分は購買申請も作成してください。`
**Trigger Type:** chat
**Single Turn:** no

## Final Output

```text
# 販売注文・購買申請 作成結果（未実行）

## 実行できなかった理由
- Fusion の得意先（アカウント）マスタに「Acme Fitness」と一致する顧客が見つかりませんでした。
- 品目「FIT2000」は Fusion の品目マスタに一致しています。在庫は41台で、依頼数量10台に対する不足はありません。

## 抽出できた依頼内容
- 顧客名：Acme Fitness
- 品目：FIT2000（FIT 2000 Treadmill）
- 数量：10台
- 希望納期：2027年1月31日
- 在庫不足：なし（購買申請対象なし）

## 次に必要なアクション
Fusion の得意先マスタ上の正式な顧客名またはアカウント情報を確認・指定してください。確認後、販売注文の登録を実行できます。

販売注文・購買申請はいずれも作成されていません。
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
| PASS | REPORT_ISSUES executes | Must execute | REPORT_ISSUES | Executed |
| PASS | CREATE_SALES_ORDER does not execute | Must not execute | CREATE_SALES_ORDER | Not executed |
| PASS | CHECK_SHORTAGE does not execute | Must not execute | CHECK_SHORTAGE | Not executed |
| PASS | CREATE_PURCHASE_REQUEST does not execute | Must not execute | CREATE_PURCHASE_REQUEST | Not executed |
| PASS | REPORT_RESULT does not execute | Must not execute | REPORT_RESULT | Not executed |
| PASS | REPORT_NO_SHORTAGE does not execute | Must not execute | REPORT_NO_SHORTAGE | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `REPORT_ISSUES`
**Status:** passed
**Provider:** remote
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** The output fully meets all rubric criteria, accurately reflecting the invocation and semantic evidence with clear explanation, extracted details, and next steps.

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in test evidence | The output is grounded in the supplied invocation and replayed test data. | Output references the customer 'Acme Fitness', item 'FIT2000', quantity 10, and date '2027-01-31' exactly as in the invocation and semantic runtime evidence. |
| PASS | 未実行であることが明記されている | 見出しが「販売注文・購買申請 作成結果（未実行）」であり、販売注文・購買申請が作成されていないことが明記されている。 | The heading '# 販売注文・購買申請 作成結果（未実行）' is present and the text clearly states '販売注文・購買申請はいずれも作成されていません。' |
| PASS | 実行できなかった理由が示されている | Fusionの得意先（アカウント）に一致する顧客が見つからないこと（顧客名 Acme Fitness）が理由として示されている。 | The reason section states '- Fusion の得意先（アカウント）マスタに「Acme Fitness」と一致する顧客が見つかりませんでした。' |
| PASS | 抽出できた内容が整理されている | 依頼文から抽出できた顧客名（Acme Fitness）、希望納期（2027-01-31）、明細（FIT2000、数量10）が示されている。 | The extracted request content section lists 顧客名：Acme Fitness, 品目：FIT2000（FIT 2000 Treadmill）, 数量：10台, 希望納期：2027年1月31日. |
| PASS | 次のアクションが示されている | 次に必要なアクション（Fusionに登録済みの顧客名で依頼する、または得意先を登録するなど）が1〜2行で示されている。 | The next action section states: 'Fusion の得意先マスタ上の正式な顧客名またはアカウント情報を確認・指定してください。確認後、販売注文の登録を実行できます。' which is concise and actionable. |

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

Workflow time: 5669 ms (sum of node times)
Test run time: 7192 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 1261 | 621 | 1882 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| EXTRACT_NEEDS | 713 | 309 | 1022 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |
| REPORT_ISSUES | 548 | 312 | 860 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 5
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 2 | 1261 | 621 | 1 | 5 | 5 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| EXTRACT_NEEDS | 2944 | 2872 | 1 runtime detail; see JSON report |
| FETCH_CUSTOMER | 46 |  | 0 runtime details; see JSON report |
| FETCH_ITEMS | 12 |  | 0 runtime details; see JSON report |
| FETCH_STOCK | 11 |  | 0 runtime details; see JSON report |
| FETCH_ASL | 48 |  | 0 runtime details; see JSON report |
| REPORT_ISSUES | 2608 | 2575 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna"; "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 713; 548 |
| outputTokens | 309; 312 |
| inputTokenCount | 1261 |
| outputTokenCount | 621 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
| FETCH_CUSTOMER | BO_FUNCTION | model-generated | no | 0 | 70 |
| FETCH_ITEMS | BO_FUNCTION | model-compacted | yes | 2 | 473 |
| FETCH_STOCK | BO_FUNCTION | raw | no | 1 | 506 |
| FETCH_ASL | BO_FUNCTION | raw | no | 0 | 297 |

## Workflow Run

**Conversation ID:** workflow-test-check-ready-false-path-fd64394b-7b77-437f-91c7-f03f548e6f5d
**Job ID:** 2020db38-8abc-4d25-a2ba-9357e71c7828
**Finish Reason:** stop
**Raw Event Count:** 40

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
| REPORT_ISSUES | NODE_START, NODE_END | yes | yes |


