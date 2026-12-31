# Workflow Test Result: init-display

**Status:** PASSED
**Workflow:** FORECAST_INCREASE_PLAN_PR (DRAFT v94535310)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitDisplay trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** live
**Evaluation:** hybrid
**Workflow Time:** 11813 ms (sum of node times)
**Test Run Time:** 15715 ms
**Test File:** `test/workflows/forecast_increase_plan_pr/init-display.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-display\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-display\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-display\result.html`

## Test Intent

**Type:** sync-plan app-stage
**Intent:** Verify the workflow routes the Agentic App InitDisplay trigger context through its dedicated app-stage path and returns the expected app-stage output.

## Invocation

**Message:** `アプリ起動時の内示管理パネルを表示して。`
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
<oraInfoDisplay key="contextual">
{
  "title": "Shortages and Forecast Increases",
  "patternId": "multiRecordWidget",
  "description": "Key shortage risks and recent forecast increases",
  "properties": {
    "subtitle": "Shortage alerts sorted by purchase amount, followed by forecast increases",
    "cols": [
      "Category",
      "Item / Customer",
      "Quantity",
      "Amount / Revision",
      "Decision"
    ],
    "rows": [
      {
        "cells": [
          "Shortage",
          "P-003 / Automotive SoC (ADAS)",
          "280",
          "12,600,000円",
          {
            "type": "badge",
            "text": "Decision Required",
            "priority": "alert"
          }
        ]
      },
      {
        "cells": [
          "Shortage",
          "P-001 / 32bit Microcontroller",
          "2,900",
          "5,550,000円",
          {
            "type": "badge",
            "text": "Decision Required",
            "priority": "alert"
          }
        ]
      },
      {
        "cells": [
          "Shortage",
          "P-011 / Automotive DC-DC Converter",
          "3,100",
          "4,375,000円",
          {
            "type": "badge",
            "text": "Decision Required",
            "priority": "alert"
          }
        ]
      },
      {
        "cells": [
          "Shortage",
          "P-009 / 8MP Image Sensor",
          "600",
          "2,880,000円",
          "Not Required"
        ]
      },
      {
        "cells": [
          "Shortage",
          "P-005 / Power IC",
          "3,000",
          "2,340,000円",
          "Not Required"
        ]
      },
      {
        "cells": [
          "Shortage",
          "P-007 / Temperature Sensor IC",
          "4,000",
          "1,040,000円",
          "Not Required"
        ]
      },
      {
        "cells": [
          "Forecast Increase",
          "P-008 / Seiwa Electronics Industry",
          "8,000 → 12,000 (+4,000)",
          "Revision 2",
          "—"
        ]
      },
      {
        "cells": [
          "Forecast Increase",
          "P-001 / Minato Electric",
          "2,000 → 4,500 (+2,500)",
          "Revision 2",
          "—"
        ]
      },
      {
        "cells": [
          "Forecast Increase",
          "P-003 / Frontier Robotics",
          "120 → 260 (+140)",
          "Revision 2",
          "—"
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
**Overall Score:** 4/5
**Minimum Score:** 4/5
**Summary:** InitDisplay は multiRecordWidget で不足アラートと内示増を表示し、数値はデータと整合している。見出しの一部が英語表記。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | 最終出力は FETCH_CONTEXT が集計したデータに基づき、oraInfoDisplay が patternId=multiRecordWidget で出力されている。 |
| PASS | 一覧ウィジェットが出力される | oraInfoDisplay が1つ出力され、patternId が multiRecordWidget である。 | 不足上位の P-003（不足280個／推奨発注300個／12,600,000円・決裁要）と P-001（不足2,900個／5,550,000円・決裁要）、内示増3件が示されている。 |
| PASS | 数値がデータに基づく | 不足数量や金額などの数値が内蔵デモデータと整合し、推測値が含まれていない。 | 金額・数量は内蔵データと一致し、存在しない明細や数値の創作はない。ただし一部の見出しが英語表記である。 |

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

Workflow time: 11813 ms (sum of node times)
Test run time: 15715 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 21109 | 1434 | 22543 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 21109 | 1434 | 22543 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 21109 | 1434 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| BUILD_STARTUP_VIEW | 11813 | 11764 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 21109 |
| outputTokens | 1434 |
| inputTokenCount | 21109 |
| outputTokenCount | 1434 |

## Test Data

Not applicable; live data source.

## Workflow Run

**Conversation ID:** workflow-test-init-display-6aaa5236-059c-4cc3-a136-5c9b60932891
**Job ID:** bbe9391f-f21c-4b8d-9f91-58ca63a05f17
**Finish Reason:** stop
**Raw Event Count:** 68

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| BUILD_STARTUP_VIEW | NODE_START, NODE_END | yes | yes |


