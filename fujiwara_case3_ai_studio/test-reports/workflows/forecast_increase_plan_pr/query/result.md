# Workflow Test Result: query

**Status:** PASSED
**Workflow:** FORECAST_INCREASE_PLAN_PR (DRAFT v94535310)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App Query trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** live
**Evaluation:** hybrid
**Workflow Time:** 6727 ms (sum of node times)
**Test Run Time:** 8109 ms
**Test File:** `test/workflows/forecast_increase_plan_pr/query.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\query\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\query\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\query\result.html`

## Test Intent

**Type:** sync-plan app-stage
**Intent:** Verify the workflow routes the Agentic App Query trigger context through its dedicated app-stage path and returns the expected app-stage output.

## Invocation

**Message:** `内示が増えた商品と、その不足数量の内訳を教えて。`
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
<oraInfoDisplay key="list">
{
  "title": "内示増加品と不足数量の内訳",
  "patternId": "multiRecordWidget",
  "description": "2027年1月の内示増加3品目と不足数量を、計算要素別に表示しています。",
  "properties": {
    "subtitle": "不足数量＝受注残＋内示残＋安全在庫－（有効在庫＋入荷予定）",
    "cols": [
      "商品",
      "顧客",
      "内示変更",
      "販売計画",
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
          "P-001 32bit マイコン",
          "ミナト電機株式会社",
          "2,000個→4,500個（＋2,500個）",
          "5,500個",
          2300,
          2600,
          5000,
          5000,
          2000,
          2900,
          3000,
          "5,550,000円"
        ]
      },
      {
        "cells": [
          "P-003 車載 SoC (ADAS)",
          "フロンティアロボティクス株式会社",
          "120個→260個（＋140個）",
          "260個",
          120,
          140,
          200,
          180,
          0,
          280,
          300,
          "12,600,000円"
        ]
      },
      {
        "cells": [
          "P-008 基板対基板コネクタ",
          "セイワ電子工業株式会社",
          "8,000個→12,000個（＋4,000個）",
          "10,000個",
          7000,
          1000,
          8000,
          14000,
          0,
          2000,
          2000,
          "840,000円"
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
**Summary:** 内示増3件と不足内訳を、計算要素（受注残・内示残・安全在庫・有効在庫・入荷予定）ごとに正しく提示している。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | 回答は ANSWER_QUESTION に渡されたデータに基づき、InitDisplay など他ステージは実行されていない。 |
| PASS | 内示増を正しく指摘 | 内示が増加した3件の顧客・商品と増加数量に言及している。 | 内示増3件（P-008 +4,000、P-001 +2,500、P-003 +140）を顧客名付きで示している。 |
| PASS | 不足内訳を示す | 不足数量の計算内訳（受注残・内示残・安全在庫・有効在庫・入荷予定）を示している。 | 不足数量を「受注残＋内示残＋安全在庫−（有効在庫＋入荷予定）」の内訳列で説明し、推奨発注数量と不足金額も一致している。 |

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

Workflow time: 6727 ms (sum of node times)
Test run time: 8109 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 20677 | 858 | 21535 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| ANSWER_QUESTION | 20677 | 858 | 21535 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 15
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 20677 | 858 | 3 | 5 | 15 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| ANSWER_QUESTION | 6727 | 6680 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 20677 |
| outputTokens | 858 |
| inputTokenCount | 20677 |
| outputTokenCount | 858 |

## Test Data

Not applicable; live data source.

## Workflow Run

**Conversation ID:** workflow-test-query-13896926-82ab-4f0e-b161-337f6e292f7a
**Job ID:** c847efa1-829a-4f95-8281-04ae710db6ed
**Finish Reason:** stop
**Raw Event Count:** 57

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| ANSWER_QUESTION | NODE_START, NODE_END | yes | yes |


