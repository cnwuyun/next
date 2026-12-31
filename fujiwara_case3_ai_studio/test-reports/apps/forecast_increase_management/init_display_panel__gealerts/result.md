# init_display_panel__gealerts

Status: passed
App: FORECAST_INCREASE_MANAGEMENT
Panel: 在庫不足アラート アドバイザー (panel__gealerts)
Workflow: FORECAST_PANEL_SHORTAGE_ALERTS
Judge: passed (5/5)
HTML Report: test-reports/apps/forecast_increase_management/init_display_panel__gealerts/result.html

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
<oraInfoDisplay key="list">{"title":"在庫不足アラート","patternId":"multiRecordWidget","description":"最も注意すべき明細は、P-003 車載 SoC (ADAS)です。不足数量280個、発注金額12,600,000円で、決裁が必要です。","properties":{"subtitle":"不足金額の大きい順に、上位6件を表示","cols":["商品","不足数量","推奨発注数","発注金額","決裁"],"rows":[{"cells":["P-003 車載 SoC (ADAS)","280個","300個","12,600,000円",{"type":"badge","text":"決裁要","priority":"alert"}]},{"cells":["P-001 32bit マイコン","2,900個","3,000個","5,550,000円",{"type":"badge","text":"決裁要","priority":"alert"}]},{"cells":["P-011 車載 DC-DC コンバータ","3,100個","3,500個","4,375,000円",{"type":"badge","text":"決裁要","priority":"alert"}]},{"cells":["P-009 イメージセンサ 8MP","600個","600個","2,880,000円","不要"]},{"cells":["P-005 電源 IC","3,000個","3,000個","2,340,000円","不要"]},{"cells":["P-007 温度センサ IC","4,000個","4,000個","1,040,000円","不要"]}]}}</oraInfoDisplay>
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

Status: passed (5/5)
Summary: パネル専用ワークフローのデータが multiRecordWidget で表示され、パネル固有の一覧が確認できた。
- Passed: ウィジェット形式が正しい - oraInfoDisplay が multiRecordWidget として出力され、対象パネルの列構成になっている。 - oraInfoDisplay が patternId=multiRecordWidget で出力され、パネル固有の指標（不足数量, 推奨発注, 12,600,000）を含む列構成になっている。
- Passed: 数値がデータに基づく - 表示された数値・状態が内蔵データと整合し、存在しない行や値が補われていない。 - 表示された数値・状態は内蔵データと整合し、存在しない行や値の補完は確認されない。

## Runtime Metrics

Workflow time: 5411 ms (sum of node times)
Test run time: 7067 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20279 | 620 | 20899 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20279 | 620 | 20899 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20279 | 620 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 5411 | 5364 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20279 |
| outputTokens | 620 |
| inputTokenCount | 20279 |
| outputTokenCount | 620 |

## Test Data

Capture policy: record-later

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
