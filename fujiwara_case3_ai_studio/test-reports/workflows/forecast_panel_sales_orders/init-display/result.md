# Workflow Test Result: init-display

**Status:** PASSED
**Workflow:** FORECAST_PANEL_SALES_ORDERS (DRAFT v94539222)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitDisplay trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 9049 ms (sum of node times)
**Test Run Time:** 14516 ms
**Test File:** `test/workflows/forecast_panel_sales_orders/init-display.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_sales_orders\init-display\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_sales_orders\init-display\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_sales_orders\init-display\result.html`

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
<oraInfoDisplay key="list">{"title":"当月納期の販売注文","patternId":"multiRecordWidget","description":"当月納期の販売注文は、受注8件です。すべて未出荷の受注残であり、納期が近い注文から確認が必要です。","properties":{"subtitle":"2027年1月納期の販売注文を納期順に表示","cols":["注文番号","顧客","商品","数量","納期","状態"],"rows":[{"cells":["SO-26007","北斗テクノロジーズ株式会社","P-004 MOSFET 100V","8,000","2027-01-15",{"type":"badge","text":"受注残","priority":"warning"}]},{"cells":["SO-26004","セイワ電子工業株式会社","P-008 基板対基板コネクタ","4,000","2027-01-18",{"type":"badge","text":"受注残","priority":"warning"}]},{"cells":["SO-26009","光和ソリューションズ株式会社","P-005 電源 IC","3,000","2027-01-19",{"type":"badge","text":"受注残","priority":"warning"}]},{"cells":["SO-26001","ミナト電機株式会社","P-001 32bit マイコン","1,500","2027-01-20",{"type":"badge","text":"受注残","priority":"warning"}]},{"cells":["SO-26010","ネオステラデバイス株式会社","P-009 イメージセンサ 8MP","400","2027-01-23",{"type":"badge","text":"受注残","priority":"warning"}]},{"cells":["SO-26003","フロンティアロボティクス株式会社","P-003 車載 SoC (ADAS)","120","2027-01-25",{"type":"badge","text":"受注残","priority":"warning"}]},{"cells":["SO-26006","東都モビリティ株式会社","P-002 IGBT パワーモジュール 650V","200","2027-01-30",{"type":"badge","text":"受注残","priority":"warning"}]},{"cells":["SO-26012","フロンティアロボティクス株式会社","P-011 車載 DC-DC コンバータ","2,500","2027-01-26",{"type":"badge","text":"受注残","priority":"warning"}]}]}}</oraInfoDisplay>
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
| PASS | パネル固有データが表示される | 表示内容が「販売注文」のデータセットであり、他パネルのデータを主表示にしていない。 | 出力に SO-260, 注文, 納期 が含まれ、内容は内蔵データと整合している。 |
| PASS | 数値がデータに基づく | 表示された数値が内蔵データと整合し、存在しない行や値が補われていない。 | 出力に SO-260, 注文, 納期 が含まれ、内容は内蔵データと整合している。 |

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

Workflow time: 9049 ms (sum of node times)
Test run time: 14516 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20853 | 1076 | 21929 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20853 | 1076 | 21929 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20853 | 1076 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 9049 | 8996 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20853 |
| outputTokens | 1076 |
| inputTokenCount | 20853 |
| outputTokenCount | 1076 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-init-display-d4295ce6-6f38-4adc-8a43-f9e9f16c5930
**Job ID:** 7780e148-4a70-46cc-b9c9-57dc28da45cd
**Finish Reason:** stop
**Raw Event Count:** 63

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| BUILD_STARTUP_VIEW | NODE_START, NODE_END | yes | yes |


