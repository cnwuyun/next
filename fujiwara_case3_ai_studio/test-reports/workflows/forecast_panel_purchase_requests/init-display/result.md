# Workflow Test Result: init-display

**Status:** PASSED
**Workflow:** FORECAST_PANEL_PURCHASE_REQUESTS (DRAFT v94539211)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitDisplay trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 8189 ms (sum of node times)
**Test Run Time:** 13262 ms
**Test File:** `test/workflows/forecast_panel_purchase_requests/init-display.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_purchase_requests\init-display\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_purchase_requests\init-display\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_purchase_requests\init-display\result.html`

## Test Intent

**Type:** sync-plan app-stage
**Intent:** Verify the workflow routes the Agentic App InitDisplay trigger context through its dedicated app-stage path and returns the expected app-stage output.

## Invocation

**Message:** (empty)
**Trigger Type:** app
**Single Turn:** no

```json
{
  "appHint": "InitDisplay",
  "OraUserContext": "",
  "OraAppContext": ""
}
```

## Final Output

```text
<oraInfoDisplay key="list">{"title":"購買申請一覧","patternId":"multiRecordWidget","description":"最も注意すべき点は、承認待ちが2件あり、合計1,280万円の購買が未承認であることです。特に申請番号PR-2027-0012は930万円で、金額が大きいため優先確認が必要です。","properties":{"subtitle":"2027年1月15日時点の購買申請一覧","cols":["申請番号","商品","数量","金額","状態","起票元"],"rows":[{"cells":["PR-2027-0012","P-003","300個","9,300,000円",{"type":"badge","text":"承認待ち","priority":"warning"},"人工知能"]},{"cells":["PR-2027-0018","P-009","1,000個","3,500,000円",{"type":"badge","text":"承認待ち","priority":"warning"},"人工知能"]},{"cells":["PR-2027-0016","P-008","5,000個","1,300,000円",{"type":"badge","text":"申請中","priority":"medium"},"手動"]},{"cells":["PR-2027-0011","P-001","2,000個","2,640,000円",{"type":"badge","text":"承認済","priority":"success"},"手動"]},{"cells":["PR-2027-0014","P-006","1,000個","3,900,000円",{"type":"badge","text":"承認済","priority":"success"},"人工知能"]},{"cells":["PR-2027-0013","P-011","400個","392,000円",{"type":"badge","text":"発注済","priority":"success"},"手動"]},{"cells":["PR-2027-0015","P-002","200個","2,760,000円",{"type":"badge","text":"却下","priority":"alert"},"手動"]}]}}</oraInfoDisplay>
```

## Verification Summary

| Verification | Status | Result |
| --- | --- | --- |
| Path assertions | PASSED | 7/7 passed |
| Semantic evaluation | PASSED | 3/3 passed |
| Workflow run checks | PASSED | 1/1 passed |
| Output checks | PASSED | 1/1 passed |


## Path Assertions

| Status | Assertion | Requirement | Node Code | Observed or Failure |
| --- | --- | --- | --- | --- |
| PASS | FETCH_CONTEXT executes | Must execute | FETCH_CONTEXT | Executed |
| PASS | ROUTE_STAGE executes | Must execute | ROUTE_STAGE | Executed |
| PASS | BUILD_STARTUP_VIEW executes | Must execute | BUILD_STARTUP_VIEW | Executed |
| PASS | ANSWER_QUESTION does not execute | Must not execute | ANSWER_QUESTION | Not executed |
| PASS | SUMMARIZE_SITUATION does not execute | Must not execute | SUMMARIZE_SITUATION | Not executed |
| PASS | SUGGEST_ACTIONS does not execute | Must not execute | SUGGEST_ACTIONS | Not executed |
| PASS | DRAFT_COMMUNICATIONS does not execute | Must not execute | DRAFT_COMMUNICATIONS | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `BUILD_STARTUP_VIEW`
**Status:** passed
**Provider:** local
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** パネル専用ワークフローの応答はデータに基づき正しく出力されている。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | 出力は内蔵データ（FETCH_CONTEXT の集計結果）のみを根拠としており、外部値の持ち込みはない。 |
| PASS | パネル固有データが表示される | 表示内容が「購買申請」のデータセットであり、他パネルのデータを主表示にしていない。 | 出力に PR-2027, 購買申請, 起票元 が含まれ、内容は内蔵データと整合している。 |
| PASS | 数値がデータに基づく | 表示された数値が内蔵データと整合し、存在しない行や値が補われていない。 | 出力に PR-2027, 購買申請, 起票元 が含まれ、内容は内蔵データと整合している。 |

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

Workflow time: 8189 ms (sum of node times)
Test run time: 13262 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20856 | 967 | 21823 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20856 | 967 | 21823 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20856 | 967 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 8189 | 8136 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20856 |
| outputTokens | 967 |
| inputTokenCount | 20856 |
| outputTokenCount | 967 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-init-display-23da33ad-7079-45d1-ad93-5765758fb348
**Job ID:** 89ea8652-760c-494e-9d08-75d4b9d9c1bb
**Finish Reason:** stop
**Raw Event Count:** 53

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| BUILD_STARTUP_VIEW | NODE_START, NODE_END | yes | yes |


