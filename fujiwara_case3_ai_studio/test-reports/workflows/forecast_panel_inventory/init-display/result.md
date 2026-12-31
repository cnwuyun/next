# Workflow Test Result: init-display

**Status:** PASSED
**Workflow:** FORECAST_PANEL_INVENTORY (DRAFT v94539191)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitDisplay trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 13465 ms (sum of node times)
**Test Run Time:** 18233 ms
**Test File:** `test/workflows/forecast_panel_inventory/init-display.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_inventory\init-display\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_inventory\init-display\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_inventory\init-display\result.html`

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
<oraInfoDisplay key="list">{"title":"在庫注意一覧","patternId":"multiRecordWidget","description":"最も注意すべき点は、P-012 組込みソフトウェアライセンスが欠品していることです。P-003 車載 SoC (ADAS) は有効在庫が安全在庫を20個下回っています。","properties":{"subtitle":"商品別の在庫、引当、有効在庫、安全在庫および安全在庫との差","cols":["商品","倉庫","在庫","引当","有効在庫","安全在庫","状態"],"rows":[{"cells":["P-012 組込みソフトウェアライセンス","-（ライセンス）","0個","0個","0個","0個",{"type":"badge","text":"欠品（安全在庫差: 0個）","priority":"alert"}]},{"cells":["P-003 車載 SoC (ADAS)","本社倉庫","220個","40個","180個","200個",{"type":"badge","text":"注意（安全在庫差: -20個）","priority":"warning"}]},{"cells":["P-001 32bit マイコン","本社倉庫","6,200個","1,200個","5,000個","5,000個",{"type":"badge","text":"適正（安全在庫差: 0個）","priority":"success"}]},{"cells":["P-002 IGBT パワーモジュール 650V","本社倉庫","900個","100個","800個","500個",{"type":"badge","text":"適正（安全在庫差: +300個）","priority":"success"}]},{"cells":["P-004 MOSFET 100V","埼玉物流センター","45,000個","5,000個","40,000個","20,000個",{"type":"badge","text":"適正（安全在庫差: +20,000個）","priority":"success"}]},{"cells":["P-005 電源 IC","埼玉物流センター","12,000個","1,000個","11,000個","8,000個",{"type":"badge","text":"適正（安全在庫差: +3,000個）","priority":"success"}]},{"cells":["P-006 DDR4 メモリ 8Gb","本社倉庫","3,500個","300個","3,200個","2,000個",{"type":"badge","text":"適正（安全在庫差: +1,200個）","priority":"success"}]},{"cells":["P-007 温度センサ IC","埼玉物流センター","18,000個","2,000個","16,000個","10,000個",{"type":"badge","text":"適正（安全在庫差: +6,000個）","priority":"success"}]}]}}</oraInfoDisplay>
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
| PASS | パネル固有データが表示される | 表示内容が「在庫」のデータセットであり、他パネルのデータを主表示にしていない。 | 出力に 安全在庫, safety, 有効在庫, available, 倉庫, warehouse が含まれ、内容は内蔵データと整合している。 |
| PASS | 数値がデータに基づく | 表示された数値が内蔵データと整合し、存在しない行や値が補われていない。 | 出力に 安全在庫, safety, 有効在庫, available, 倉庫, warehouse が含まれ、内容は内蔵データと整合している。 |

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

Workflow time: 13465 ms (sum of node times)
Test run time: 18233 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20864 | 1633 | 22497 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 20864 | 1633 | 22497 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20864 | 1633 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 13465 | 13418 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20864 |
| outputTokens | 1633 |
| inputTokenCount | 20864 |
| outputTokenCount | 1633 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-init-display-566bb304-82d8-430c-b6b1-671d1d20a214
**Job ID:** 4ba7f316-a6cf-4d45-8008-f874fcafed3a
**Finish Reason:** stop
**Raw Event Count:** 71

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| BUILD_STARTUP_VIEW | NODE_START, NODE_END | yes | yes |


