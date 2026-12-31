# init_display_panel__esorders

Status: passed
App: FORECAST_INCREASE_MANAGEMENT
Panel: 販売注文 アドバイザー (panel__esorders)
Workflow: FORECAST_PANEL_SALES_ORDERS
Judge: passed (5/5)
HTML Report: test-reports/apps/forecast_increase_management/init_display_panel__esorders/result.html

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
<oraInfoDisplay key="list">{"title":"当月納期の販売注文","patternId":"multiRecordWidget","description":"当月納期の未出荷注文は12件あります。表示対象では、受注8件を納期順に確認できます。","properties":{"subtitle":"2027年1月納期の販売注文。受注を先に表示。","cols":["注文番号","顧客","商品","数量","納期","状態"],"rows":[{"cells":["SO-26007","北斗テクノロジーズ株式会社","P-004 100ボルト金属酸化膜半導体電界効果トランジスタ",8000,"2027年1月15日",{"type":"badge","text":"受注","priority":"warning"}]},{"cells":["SO-26004","セイワ電子工業株式会社","P-008 基板対基板コネクタ",4000,"2027年1月18日",{"type":"badge","text":"受注","priority":"warning"}]},{"cells":["SO-26009","光和ソリューションズ株式会社","P-005 電源集積回路",3000,"2027年1月19日",{"type":"badge","text":"受注","priority":"warning"}]},{"cells":["SO-26001","ミナト電機株式会社","P-001 32ビットマイコン",1500,"2027年1月20日",{"type":"badge","text":"受注","priority":"warning"}]},{"cells":["SO-26010","ネオステラデバイス株式会社","P-009 8メガピクセルイメージセンサ",400,"2027年1月23日",{"type":"badge","text":"受注","priority":"warning"}]},{"cells":["SO-26003","フロンティアロボティクス株式会社","P-003 車載運転支援用システムオンチップ",120,"2027年1月25日",{"type":"badge","text":"受注","priority":"warning"}]},{"cells":["SO-26012","フロンティアロボティクス株式会社","P-011 車載直流直流変換器",2500,"2027年1月26日",{"type":"badge","text":"受注","priority":"warning"}]},{"cells":["SO-26006","東都モビリティ株式会社","P-002 電力モジュール650ボルト",200,"2027年1月30日",{"type":"badge","text":"受注","priority":"warning"}]}]}}</oraInfoDisplay>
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
- Passed: ウィジェット形式が正しい - oraInfoDisplay が multiRecordWidget として出力され、対象パネルの列構成になっている。 - oraInfoDisplay が patternId=multiRecordWidget で出力され、パネル固有の指標（SO-260, 納期）を含む列構成になっている。
- Passed: 数値がデータに基づく - 表示された数値・状態が内蔵データと整合し、存在しない行や値が補われていない。 - 表示された数値・状態は内蔵データと整合し、存在しない行や値の補完は確認されない。

## Runtime Metrics

Workflow time: 16888 ms (sum of node times)
Test run time: 22084 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20853 | 2125 | 22978 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20853 | 2125 | 22978 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20853 | 2125 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 16888 | 16834 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20853 |
| outputTokens | 2125 |
| inputTokenCount | 20853 |
| outputTokenCount | 2125 |

## Test Data

Capture policy: record-later

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
