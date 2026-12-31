# init_display_panel__pprovals

Status: passed
App: FORECAST_INCREASE_MANAGEMENT
Panel: 購買申請決裁 アドバイザー (panel__pprovals)
Workflow: FORECAST_PANEL_PENDING_APPROVALS
Judge: passed (5/5)
HTML Report: test-reports/apps/forecast_increase_management/init_display_panel__pprovals/result.html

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
<oraInfoDisplay key="list">{"title":"購買申請承認待ち","patternId":"multiRecordWidget","description":"承認待ちは2件、合計12,800,000円です。最も高額なP-003の申請額は9,300,000円で、必要日は2027-02-20です。","properties":{"subtitle":"承認判断に必要な申請内容、必要日、決裁理由を金額の大きい順に表示","cols":["申請番号","商品","数量","金額","必要日","状態"],"rows":[{"cells":["PR-2027-0012","P-003 車載 SoC (ADAS)（理由：車載 SoC の内示増対応）","300個","9,300,000円","2027-02-20",{"type":"badge","text":"承認待ち","priority":"warning"}]},{"cells":["PR-2027-0018","P-009 イメージセンサ 8MP（理由：イメージセンサ内示増対応）","1,000個","3,500,000円","2027-02-28",{"type":"badge","text":"承認待ち","priority":"warning"}]}]}}</oraInfoDisplay>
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
- Passed: ウィジェット形式が正しい - oraInfoDisplay が multiRecordWidget として出力され、対象パネルの列構成になっている。 - oraInfoDisplay が patternId=multiRecordWidget で出力され、パネル固有の指標（PR-2027-0012, PR-2027-0018, 12,800,000）を含む列構成になっている。
- Passed: 数値がデータに基づく - 表示された数値・状態が内蔵データと整合し、存在しない行や値が補われていない。 - 表示された数値・状態は内蔵データと整合し、存在しない行や値の補完は確認されない。

## Runtime Metrics

Workflow time: 8736 ms (sum of node times)
Test run time: 12078 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20867 | 976 | 21843 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20867 | 976 | 21843 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20867 | 976 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 8736 | 8694 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20867 |
| outputTokens | 976 |
| inputTokenCount | 20867 |
| outputTokenCount | 976 |

## Test Data

Capture policy: record-later

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
