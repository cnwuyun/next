# init_display_panel__thistory

Status: passed with caveats
Validation caveats: 1 semantic criterion has caveats. The test remains passed because its configured gate passed.
App: FORECAST_INCREASE_MANAGEMENT
Panel: 内示＆履歴 アドバイザー (panel__thistory)
Workflow: FORECAST_PANEL_FORECAST_HISTORY
Judge: passed (4/5)
HTML Report: test-reports/apps/forecast_increase_management/init_display_panel__thistory/result.html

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
<oraInfoDisplay key="list">{"title":"内示最新版と版履歴","patternId":"multiRecordWidget","description":"内示増加は3件です。最大の増加はセイワ電子工業株式会社の基板対基板コネクタで、前回8,000個から今回12,000個へ4,000個増加しています。","properties":{"subtitle":"2027年1月の内示最新版と版履歴","cols":["顧客","商品","前回内示","今回内示","増減","版"],"rows":[{"cells":["セイワ電子工業株式会社","P-008 基板対基板コネクタ","8,000個","12,000個","+4,000個","第2版"]},{"cells":["ミナト電機株式会社","P-001 32bit マイコン","2,000個","4,500個","+2,500個","第2版"]},{"cells":["フロンティアロボティクス株式会社","P-003 車載 SoC (ADAS)","120個","260個","+140個","第2版"]},{"cells":["東都モビリティ株式会社","P-001 32bit マイコン","0個","1,000個","0個","第1版"]},{"cells":["北斗テクノロジーズ株式会社","P-004 MOSFET 100V","0個","20,000個","0個","第1版"]},{"cells":["光和ソリューションズ株式会社","P-005 電源 IC","0個","6,000個","0個","第1版"]}]}}</oraInfoDisplay>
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
Summary: パネル固有の一覧が確認できなかった。
- Failed: ウィジェット形式が正しい - oraInfoDisplay が multiRecordWidget として出力され、対象パネルの列構成になっている。 - oraInfoDisplay が patternId=multiRecordWidget で出力され、パネル固有の指標（4,000）を含む列構成になっている。
- Passed: 数値がデータに基づく - 表示された数値・状態が内蔵データと整合し、存在しない行や値が補われていない。 - 表示された数値・状態は内蔵データと整合し、存在しない行や値の補完は確認されない。

## Runtime Metrics

Workflow time: 9390 ms (sum of node times)
Test run time: 11075 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20860 | 1159 | 22019 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20860 | 1159 | 22019 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20860 | 1159 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 9390 | 9336 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20860 |
| outputTokens | 1159 |
| inputTokenCount | 20860 |
| outputTokenCount | 1159 |

## Test Data

Capture policy: record-later

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
