# init_display_panel__nventory

Status: passed
App: FORECAST_INCREASE_MANAGEMENT
Panel: 在庫 アドバイザー (panel__nventory)
Workflow: FORECAST_PANEL_INVENTORY
Judge: passed (5/5)
HTML Report: test-reports/apps/forecast_increase_management/init_display_panel__nventory/result.html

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
<oraInfoDisplay key="list">{"title":"在庫状況一覧","patternId":"multiRecordWidget","description":"最も注意すべき点は、P-012が在庫・有効在庫ともに0個で欠品していることです。P-003も有効在庫が安全在庫を20個下回っています。","properties":{"subtitle":"商品別の在庫、引当、有効在庫、安全在庫および安全在庫との差","cols":["商品","倉庫","在庫","引当","有効在庫","安全在庫","状態"],"rows":[{"cells":["P-012 組込みソフトウェアライセンス","-（ライセンス）","0個","0個","0個","0個",{"type":"badge","text":"欠品（安全在庫差：0個）","priority":"alert"}]},{"cells":["P-003 車載 SoC (ADAS)","本社倉庫","220個","40個","180個","200個",{"type":"badge","text":"注意（安全在庫差：-20個）","priority":"warning"}]},{"cells":["P-001 32bit マイコン","本社倉庫","6,200個","1,200個","5,000個","5,000個",{"type":"badge","text":"適正（安全在庫差：0個）","priority":"success"}]},{"cells":["P-002 IGBT パワーモジュール 650V","本社倉庫","900個","100個","800個","500個",{"type":"badge","text":"適正（安全在庫差：+300個）","priority":"success"}]},{"cells":["P-004 MOSFET 100V","埼玉物流センター","45,000個","5,000個","40,000個","20,000個",{"type":"badge","text":"適正（安全在庫差：+20,000個）","priority":"success"}]},{"cells":["P-005 電源 IC","埼玉物流センター","12,000個","1,000個","11,000個","8,000個",{"type":"badge","text":"適正（安全在庫差：+3,000個）","priority":"success"}]},{"cells":["P-006 DDR4 メモリ 8Gb","本社倉庫","3,500個","300個","3,200個","2,000個",{"type":"badge","text":"適正（安全在庫差：+1,200個）","priority":"success"}]},{"cells":["P-007 温度センサ IC","埼玉物流センター","18,000個","2,000個","16,000個","10,000個",{"type":"badge","text":"適正（安全在庫差：+6,000個）","priority":"success"}]}]}}</oraInfoDisplay>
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
- Passed: ウィジェット形式が正しい - oraInfoDisplay が multiRecordWidget として出力され、対象パネルの列構成になっている。 - oraInfoDisplay が patternId=multiRecordWidget で出力され、パネル固有の指標（在庫, 安全在庫, 引当）を含む列構成になっている。
- Passed: 数値がデータに基づく - 表示された数値・状態が内蔵データと整合し、存在しない行や値が補われていない。 - 表示された数値・状態は内蔵データと整合し、存在しない行や値の補完は確認されない。

## Runtime Metrics

Workflow time: 10262 ms (sum of node times)
Test run time: 11443 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20864 | 1341 | 22205 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20864 | 1341 | 22205 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20864 | 1341 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 10262 | 10214 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20864 |
| outputTokens | 1341 |
| inputTokenCount | 20864 |
| outputTokenCount | 1341 |

## Test Data

Capture policy: record-later

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |
