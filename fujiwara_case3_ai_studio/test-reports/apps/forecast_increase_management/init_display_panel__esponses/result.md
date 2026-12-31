# init_display_panel__esponses

Status: passed
App: FORECAST_INCREASE_MANAGEMENT
Panel: サプライヤー回答 アドバイザー (panel__esponses)
Workflow: FORECAST_PANEL_SUPPLIER_RESPONSES
Judge: passed (4/5)
HTML Report: test-reports/apps/forecast_increase_management/init_display_panel__esponses/result.html

## Invocation

Trigger: app
Message: (empty)
Parameters:
```json
{
  "appHint": "InitDisplay",
  "OraUserContext": "",
  "OraAppContext": ""
}
```

## Final Output

```text
<oraInfoDisplay key="list">{"title":"Supplier Responses","patternId":"multiRecordWidget","description":"The most important concern is that the response for P-001 32bit Microcontroller is still pending, with a response deadline of 2027-01-16. P-003 has only partial supply confirmed, with the remainder scheduled for 2027-03-10.","properties":{"subtitle":"Supplier production and delivery responses","cols":["Response ID","Product","Supplier","Status","Response Details","Delivery Date"],"rows":[{"cells":["SR-2027-002","P-001 32bit Microcontroller","S-001 Asian Semiconductor",{"type":"badge","text":"AWAITING RESPONSE","priority":"warning"},"Production increase availability under confirmation (response deadline: 2027-01-16)","Deadline: 2027-01-16"]},{"cells":["SR-2027-001","P-003 Automotive SoC (ADAS)","S-003 Global Wafer",{"type":"badge","text":"RESPONDED","priority":"success"},"Partial increase possible (up to 200 units). 300 units by 2027-02-20; remainder by 2027-03-10.","2027-02-20 / remainder: 2027-03-10"]},{"cells":["SR-2027-003","P-008 Board-to-Board Connector","S-004 Pacific Memory",{"type":"badge","text":"RESPONDED","priority":"success"},"Full quantity supported. Delivery available on 2027-01-29.","2027-01-29"]}]}}</oraInfoDisplay>
```

## Widget Assertions

Passed: true
Allowed patterns: multiRecordWidget
Returned patterns: multiRecordWidget

## Path Assertions

- Passed: FETCH_CONTEXT executes - FETCH_CONTEXT (Executed.)
- Passed: ROUTE_STAGE executes - ROUTE_STAGE (Executed.)
- Passed: BUILD_STARTUP_VIEW executes - BUILD_STARTUP_VIEW (Executed.)
- Passed: ANSWER_QUESTION does not execute - ANSWER_QUESTION (Did not execute.)
- Passed: SUMMARIZE_SITUATION does not execute - SUMMARIZE_SITUATION (Did not execute.)
- Passed: SUGGEST_ACTIONS does not execute - SUGGEST_ACTIONS (Did not execute.)
- Passed: DRAFT_COMMUNICATIONS does not execute - DRAFT_COMMUNICATIONS (Did not execute.)

## Semantic Evaluation

Status: passed (4/5)
Summary: パネル専用ワークフローのデータが multiRecordWidget で表示され、パネル固有の一覧が確認できた。
- Passed: ウィジェット形式が正しい - oraInfoDisplay が multiRecordWidget として出力され、対象パネルの列構成になっている。 - oraInfoDisplay が patternId=multiRecordWidget で出力され、パネル固有の指標（SR-2027, supplier, response）を含む列構成になっている。
- Passed: 数値がデータに基づく - 表示された数値・状態が内蔵データと整合し、存在しない行や値が補われていない。 - 表示された数値・状態は内蔵データと整合し、存在しない行や値の補完は確認されない。見出しの一部が英語表記。

## Runtime Metrics

Workflow time: 6985 ms (sum of node times)
Test run time: 9037 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20859 | 770 | 21629 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20859 | 770 | 21629 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20859 | 770 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 6985 | 6936 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20859 |
| outputTokens | 770 |
| inputTokenCount | 20859 |
| outputTokenCount | 770 |

## Test Data

Capture policy: record-later

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
