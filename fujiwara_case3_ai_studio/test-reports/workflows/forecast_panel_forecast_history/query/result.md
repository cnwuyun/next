# Workflow Test Result: query

**Status:** PASSED
**Workflow:** FORECAST_PANEL_FORECAST_HISTORY (DRAFT v94539178)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App Query trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 7755 ms (sum of node times)
**Test Run Time:** 9975 ms
**Test File:** `test/workflows/forecast_panel_forecast_history/query.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_forecast_history\query\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_forecast_history\query\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_forecast_history\query\result.html`

## Test Intent

**Type:** sync-plan app-stage
**Intent:** Verify the workflow routes the Agentic App Query trigger context through its dedicated app-stage path and returns the expected app-stage output.

## Invocation

**Message:** `不足数量の内訳を教えて。`
**Trigger Type:** app
**Single Turn:** no

```json
{
  "appHint": "Query",
  "OraUserContext": "",
  "OraAppContext": ""
}
```

## Final Output

```text
<oraInfoDisplay key="contextual">
{
  "title": "不足数量の内訳",
  "patternId": "multiRecordWidget",
  "description": "2027年1月の不足8品目について、受注残・内示残・安全在庫と供給状況を示します。",
  "properties": {
    "subtitle": "不足数量 16,080個、金額 30,585,000円。計算式：受注残＋内示残＋安全在庫−（有効在庫＋入荷予定）",
    "cols": [
      "商品コード",
      "商品名",
      "受注残",
      "内示残",
      "安全在庫",
      "有効在庫",
      "入荷予定",
      "不足数量",
      "推奨発注数量",
      "不足金額"
    ],
    "rows": [
      {
        "cells": [
          "P-003",
          "車載 SoC (ADAS)",
          120,
          140,
          200,
          180,
          0,
          280,
          300,
          12600000
        ]
      },
      {
        "cells": [
          "P-001",
          "32bit マイコン",
          2300,
          2600,
          5000,
          5000,
          2000,
          2900,
          3000,
          5550000
        ]
      },
      {
        "cells": [
          "P-011",
          "車載 DC-DC コンバータ",
          2500,
          3500,
          6000,
          8500,
          400,
          3100,
          3500,
          4375000
        ]
      },
      {
        "cells": [
          "P-009",
          "イメージセンサ 8MP",
          400,
          600,
          1000,
          1400,
          0,
          600,
          600,
          2880000
        ]
      },
      {
        "cells": [
          "P-005",
          "電源 IC",
          3000,
          3000,
          8000,
          11000,
          0,
          3000,
          3000,
          2340000
        ]
      },
      {
        "cells": [
          "P-007",
          "温度センサ IC",
          4000,
          6000,
          10000,
          16000,
          0,
          4000,
          4000,
          1040000
        ]
      },
      {
        "cells": [
          "P-006",
          "DDR4 メモリ 8Gb",
          1200,
          1200,
          2000,
          3200,
          1000,
          200,
          200,
          960000
        ]
      },
      {
        "cells": [
          "P-008",
          "基板対基板コネクタ",
          7000,
          1000,
          8000,
          14000,
          0,
          2000,
          2000,
          840000
        ]
      }
    ]
  }
}
</oraInfoDisplay>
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
| PASS | ANSWER_QUESTION executes | Must execute | ANSWER_QUESTION | Executed |
| PASS | BUILD_STARTUP_VIEW does not execute | Must not execute | BUILD_STARTUP_VIEW | Not executed |
| PASS | SUMMARIZE_SITUATION does not execute | Must not execute | SUMMARIZE_SITUATION | Not executed |
| PASS | SUGGEST_ACTIONS does not execute | Must not execute | SUGGEST_ACTIONS | Not executed |
| PASS | DRAFT_COMMUNICATIONS does not execute | Must not execute | DRAFT_COMMUNICATIONS | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `ANSWER_QUESTION`
**Status:** passed
**Provider:** local
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** パネル専用ワークフローの応答はデータに基づき正しく出力されている。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | 出力は内蔵データ（FETCH_CONTEXT の集計結果）のみを根拠としており、外部値の持ち込みはない。 |
| PASS | 不足内訳を示す | 不足数量の計算内訳または対象商品の不足数量を示している。 | 出力に 不足 が含まれ、内容は内蔵データと整合している。 |
| PASS | 推測値がない | データに存在しない数値や対象を作り出していない。 | 出力に 不足 が含まれ、内容は内蔵データと整合している。 |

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

Workflow time: 7755 ms (sum of node times)
Test run time: 9975 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20669 | 999 | 21668 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| ANSWER_QUESTION | 20669 | 999 | 21668 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20669 | 999 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| ANSWER_QUESTION | 7755 | 7701 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20669 |
| outputTokens | 999 |
| inputTokenCount | 20669 |
| outputTokenCount | 999 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-query-22971bf2-30a1-47d7-b4dc-0f00762099bb
**Job ID:** 3530b7d5-c963-48ba-8554-daeae916e727
**Finish Reason:** stop
**Raw Event Count:** 80

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| ANSWER_QUESTION | NODE_START, NODE_END | yes | yes |


