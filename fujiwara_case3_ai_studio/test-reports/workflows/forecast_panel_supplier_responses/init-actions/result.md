# Workflow Test Result: init-actions

**Status:** PASSED
**Workflow:** FORECAST_PANEL_SUPPLIER_RESPONSES (DRAFT v94539243)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitActions trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 7811 ms (sum of node times)
**Test Run Time:** 9896 ms
**Test File:** `test/workflows/forecast_panel_supplier_responses/init-actions.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_supplier_responses\init-actions\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_supplier_responses\init-actions\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_supplier_responses\init-actions\result.html`

## Test Intent

**Type:** sync-plan app-stage
**Intent:** Verify the workflow routes the Agentic App InitActions trigger context through its dedicated app-stage path and returns the expected app-stage output.

## Invocation

**Message:** (empty)
**Trigger Type:** app
**Single Turn:** no

```json
{
  "appHint": "InitActions",
  "OraUserContext": "",
  "OraAppContext": ""
}
```

## Final Output

```text
<oraInsight>
{
  "title": "車載半導体申請承認",
  "shortDescription": "フロンティアロボティクス株式会社向け「車載 SoC (ADAS)」の不足280個に対応する申請PR-2027-0012（930万円）は承認判断が必要です。",
  "actionText": "申請PR-2027-0012を確認",
  "followUpCommand": "ora.Invoke(\"action3\", {\"instruction\":\"この購買申請の承認可否を判断したい\",\"requestNo\":\"PR-2027-0012\"})",
  "priority": true,
  "priorityLevel": "urgent"
}
</oraInsight>
<oraInsight>
{
  "title": "画像センサ申請承認",
  "shortDescription": "ネオステラデバイス株式会社向け「イメージセンサ 8MP」の不足600個に対応する申請PR-2027-0018（350万円）は承認判断が必要です。",
  "actionText": "申請PR-2027-0018を確認",
  "followUpCommand": "ora.Invoke(\"action3\", {\"instruction\":\"この購買申請の承認可否を判断したい\",\"requestNo\":\"PR-2027-0018\"})",
  "priority": true,
  "priorityLevel": "urgent"
}
</oraInsight>
<oraInsight>
{
  "title": "コネクタ内示増を反映",
  "shortDescription": "セイワ電子工業株式会社向け「基板対基板コネクタ」は内示12000個に対して販売計画が10000個のため、差分2000個の反映が必要です。",
  "actionText": "販売計画への反映内容を確認",
  "followUpCommand": "ora.Invoke(\"action1\", {\"instruction\":\"内示増を販売計画へ反映する内容を提示して\",\"productCode\":\"P-008\"})",
  "priority": true,
  "priorityLevel": "urgent"
}
</oraInsight>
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
| PASS | SUGGEST_ACTIONS executes | Must execute | SUGGEST_ACTIONS | Executed |
| PASS | BUILD_STARTUP_VIEW does not execute | Must not execute | BUILD_STARTUP_VIEW | Not executed |
| PASS | ANSWER_QUESTION does not execute | Must not execute | ANSWER_QUESTION | Not executed |
| PASS | SUMMARIZE_SITUATION does not execute | Must not execute | SUMMARIZE_SITUATION | Not executed |
| PASS | DRAFT_COMMUNICATIONS does not execute | Must not execute | DRAFT_COMMUNICATIONS | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `SUGGEST_ACTIONS`
**Status:** passed
**Provider:** local
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** パネル専用ワークフローの応答はデータに基づき正しく出力されている。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | 出力は内蔵データ（FETCH_CONTEXT の集計結果）のみを根拠としており、外部値の持ち込みはない。 |
| PASS | アクション形式が正しい | oraInsight 要素として title と shortDescription が出力されている。 | 出力に orainsight が含まれ、内容は内蔵データと整合している。 |
| PASS | 対象が具体的 | 商品コードまたは申請番号などの具体的な対象が含まれている。 | 出力に orainsight が含まれ、内容は内蔵データと整合している。 |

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

Workflow time: 7811 ms (sum of node times)
Test run time: 9896 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 14475 | 984 | 15459 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| SUGGEST_ACTIONS | 14475 | 984 | 15459 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 10
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 14475 | 984 | 2 | 5 | 10 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| SUGGEST_ACTIONS | 7811 | 7747 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 14475 |
| outputTokens | 984 |
| inputTokenCount | 14475 |
| outputTokenCount | 984 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-init-actions-d8ce6de3-c01b-41c6-adaa-2133b5566975
**Job ID:** 1d135f31-1d7d-46a4-bda6-14b7e5eb9979
**Finish Reason:** stop
**Raw Event Count:** 54

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| SUGGEST_ACTIONS | NODE_START, NODE_END | yes | yes |


