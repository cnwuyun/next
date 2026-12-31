# Workflow Test Result: init-display

**Status:** PASSED
**Workflow:** FORECAST_PANEL_SHORTAGE_ALERTS (DRAFT v94539233)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitDisplay trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 5087 ms (sum of node times)
**Test Run Time:** 9890 ms
**Test File:** `test/workflows/forecast_panel_shortage_alerts/init-display.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_shortage_alerts\init-display\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_shortage_alerts\init-display\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_shortage_alerts\init-display\result.html`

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
<oraInfoDisplay key="list">{"title":"在庫不足アラート","patternId":"multiRecordWidget","description":"最も注意すべき明細は、P-003 車載 SoC (ADAS)です。不足数量は280個、発注金額は12,600,000円で、決裁が必要です。","properties":{"subtitle":"不足金額の大きい順に、在庫不足商品の上位6件を表示","cols":["商品","不足数量","推奨発注数","発注金額","決裁"],"rows":[{"cells":["P-003 車載 SoC (ADAS)","280個","300個","12,600,000円",{"type":"badge","text":"決裁要","priority":"alert"}]},{"cells":["P-001 32bit マイコン","2,900個","3,000個","5,550,000円",{"type":"badge","text":"決裁要","priority":"alert"}]},{"cells":["P-011 車載 DC-DC コンバータ","3,100個","3,500個","4,375,000円",{"type":"badge","text":"決裁要","priority":"alert"}]},{"cells":["P-009 イメージセンサ 8MP","600個","600個","2,880,000円","不要"]},{"cells":["P-005 電源 IC","3,000個","3,000個","2,340,000円","不要"]},{"cells":["P-007 温度センサ IC","4,000個","4,000個","1,040,000円","不要"]}]}}</oraInfoDisplay>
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
| PASS | パネル固有データが表示される | 表示内容が「在庫不足アラート」のデータセットであり、他パネルのデータを主表示にしていない。 | 出力に 不足, 推奨, 決裁 が含まれ、内容は内蔵データと整合している。 |
| PASS | 数値がデータに基づく | 表示された数値が内蔵データと整合し、存在しない行や値が補われていない。 | 出力に 不足, 推奨, 決裁 が含まれ、内容は内蔵データと整合している。 |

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

Workflow time: 5087 ms (sum of node times)
Test run time: 9890 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20279 | 662 | 20941 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20279 | 662 | 20941 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20279 | 662 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 5087 | 5032 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20279 |
| outputTokens | 662 |
| inputTokenCount | 20279 |
| outputTokenCount | 662 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-init-display-6981dfc3-f4e6-47d1-93f8-ecfda79c135c
**Job ID:** ed1edc5e-7cc1-45db-9a26-b8814405692e
**Finish Reason:** stop
**Raw Event Count:** 43

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| BUILD_STARTUP_VIEW | NODE_START, NODE_END | yes | yes |


