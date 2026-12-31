# init_display_panel__requests

Status: passed
App: FORECAST_INCREASE_MANAGEMENT
Panel: 購買申請 アドバイザー (panel__requests)
Workflow: FORECAST_PANEL_PURCHASE_REQUESTS
Judge: passed (5/5)
HTML Report: test-reports/apps/forecast_increase_management/init_display_panel__requests/result.html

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
<oraInfoDisplay key="list">{"title":"購買申請一覧","patternId":"multiRecordWidget","description":"承認待ちの申請が2件あり、合計12,800,000円です。特にPR-2027-0012はサプライヤー回答で300個の全量対応が確定しておらず、納入分割の確認が必要です。","properties":{"subtitle":"2027年1月15日時点の購買申請","cols":["申請番号","商品","数量","金額","状態","起票元"],"rows":[{"cells":["PR-2027-0012","P-003 車載 SoC (ADAS)","300個","9,300,000円",{"type":"badge","text":"承認待ち","priority":"warning"},"AI"]},{"cells":["PR-2027-0018","P-009 イメージセンサ 8MP","1,000個","3,500,000円",{"type":"badge","text":"承認待ち","priority":"warning"},"AI"]},{"cells":["PR-2027-0016","P-008 基板対基板コネクタ","5,000個","1,300,000円",{"type":"badge","text":"申請中","priority":"medium"},"手動"]},{"cells":["PR-2027-0011","P-001 32bit マイコン","2,000個","2,640,000円",{"type":"badge","text":"承認済","priority":"success"},"手動"]},{"cells":["PR-2027-0013","P-011 車載 DC-DC コンバータ","400個","392,000円",{"type":"badge","text":"発注済","priority":"success"},"手動"]},{"cells":["PR-2027-0014","P-006 DDR4 メモリ 8Gb","1,000個","3,900,000円",{"type":"badge","text":"承認済","priority":"success"},"AI"]},{"cells":["PR-2027-0015","P-002 IGBT パワーモジュール 650V","200個","2,760,000円",{"type":"badge","text":"却下","priority":"alert"},"手動"]}]}}</oraInfoDisplay>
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
- Passed: ウィジェット形式が正しい - oraInfoDisplay が multiRecordWidget として出力され、対象パネルの列構成になっている。 - oraInfoDisplay が patternId=multiRecordWidget で出力され、パネル固有の指標（PR-2027, 購買申請, 起票元）を含む列構成になっている。
- Passed: 数値がデータに基づく - 表示された数値・状態が内蔵データと整合し、存在しない行や値が補われていない。 - 表示された数値・状態は内蔵データと整合し、存在しない行や値の補完は確認されない。

## Runtime Metrics

Workflow time: 7879 ms (sum of node times)
Test run time: 9699 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20856 | 920 | 21776 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20856 | 920 | 21776 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20856 | 920 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 7879 | 7837 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20856 |
| outputTokens | 920 |
| inputTokenCount | 20856 |
| outputTokenCount | 920 |

## Test Data

Capture policy: record-later

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
