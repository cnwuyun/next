# Workflow Test Result: init-actions

**Status:** PASSED
**Workflow:** FORECAST_INCREASE_PLAN_PR (DRAFT v94535310)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitActions trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** live
**Evaluation:** hybrid
**Workflow Time:** 4885 ms (sum of node times)
**Test Run Time:** 6212 ms
**Test File:** `test/workflows/forecast_increase_plan_pr/init-actions.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-actions\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-actions\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-actions\result.html`

## Test Intent

**Type:** sync-plan app-stage
**Intent:** Verify the workflow routes the Agentic App InitActions trigger context through its dedicated app-stage path and returns the expected app-stage output.

## Invocation

**Message:** `次に取るべきアクションを提案して。`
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
  "title": "Approve P-003 Request",
  "shortDescription": "Approval is pending for PR-2027-0012, while P-003 has a shortage of 280 units and supplier capacity is limited.",
  "actionText": "Review Approval",
  "followUpCommand": "ora.Invoke(\"action3\", {\"instruction\":\"この購買申請の承認可否を判断したい\",\"requestNo\":\"PR-2027-0012\"})"
}
</oraInsight>
<oraInsight>
{
  "title": "Purchase P-001 Shortage",
  "shortDescription": "P-001 has a shortage of 2,900 units and the supplier response is due by 2027-01-16.",
  "actionText": "Prepare Purchase Request",
  "followUpCommand": "ora.Invoke(\"action2\", {\"instruction\":\"不足数量の購買申請を起票する内容を提示して\",\"productCode\":\"P-001\"})"
}
</oraInsight>
<oraInsight>
{
  "title": "Purchase P-011 Shortage",
  "shortDescription": "P-011 has a shortage of 3,100 units despite an existing purchase order for 400 units.",
  "actionText": "Prepare Purchase Request",
  "followUpCommand": "ora.Invoke(\"action2\", {\"instruction\":\"不足数量の購買申請を起票する内容を提示して\",\"productCode\":\"P-011\"})"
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
**Summary:** 実データに紐づくアクション3件を oraInsight で提案し、action2／action3 の参照も正しい。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | FETCH_CONTEXT の実データに基づく oraInsight が3件出力されている。 |
| PASS | アクション形式が正しい | oraInsight 要素として title と shortDescription が出力されている。 | PR-2027-0012 の承認判断、P-001 の不足2,900個への購買申請起票など、対象が具体的である。 |
| PASS | 対象が具体的 | 提案に対象の顧客・商品または申請番号が含まれている。 | followUpCommand は定義済み action3／action2 を正しい payload で参照し、存在しない対象の提案はない。 |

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

Workflow time: 4885 ms (sum of node times)
Test run time: 6212 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 15077 | 591 | 15668 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| SUGGEST_ACTIONS | 15077 | 591 | 15668 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 10
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 15077 | 591 | 2 | 5 | 10 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| SUGGEST_ACTIONS | 4885 | 4844 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 15077 |
| outputTokens | 591 |
| inputTokenCount | 15077 |
| outputTokenCount | 591 |

## Test Data

Not applicable; live data source.

## Workflow Run

**Conversation ID:** workflow-test-init-actions-0ed4ffc5-9423-46d2-8264-880d014b223c
**Job ID:** 34a42dd2-87df-4050-8225-02668f0b339e
**Finish Reason:** stop
**Raw Event Count:** 39

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| SUGGEST_ACTIONS | NODE_START, NODE_END | yes | yes |


