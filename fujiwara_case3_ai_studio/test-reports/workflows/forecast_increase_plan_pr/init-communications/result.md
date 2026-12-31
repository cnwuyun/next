# Workflow Test Result: init-communications

**Status:** PASSED
**Workflow:** FORECAST_INCREASE_PLAN_PR (DRAFT v94535310)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitCommunications trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** live
**Evaluation:** hybrid
**Workflow Time:** 13055 ms (sum of node times)
**Test Run Time:** 14179 ms
**Test File:** `test/workflows/forecast_increase_plan_pr/init-communications.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-communications\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-communications\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-communications\result.html`

## Test Intent

**Type:** sync-plan app-stage
**Intent:** Verify the workflow routes the Agentic App InitCommunications trigger context through its dedicated app-stage path and returns the expected app-stage output.

## Invocation

**Message:** (empty)
**Trigger Type:** app
**Single Turn:** no

```json
{
  "appHint": "InitCommunications",
  "OraUserContext": "",
  "OraAppContext": ""
}
```

## Final Output

```text
<oraComms>
{"title":"Customer response on increased forecast for P-003","shortDescription":"Draft email to Frontier Robotics regarding the increased forecast and supply feasibility under confirmation.","actionText":"Edit and send email","type":"email","content":"Dear Procurement Department,\n\nThank you for revising your January 2027 forecast for P-003, Automotive SoC (ADAS), from 120 units to 260 units.\n\nBased on the current supply situation, the shortage is estimated at 280 units, including safety stock. We are currently confirming supply feasibility with Global Wafer. The supplier has indicated that 200 units may be available by February 20, 2027, while the remaining quantity is currently expected no earlier than March 10, 2027. These dates are not yet a firm delivery commitment.\n\nThe supplier’s response deadline is January 16, 2027. We will provide a formal response promptly after completing the confirmation. Until then, please consider the delivery schedule under review.\n\nSincerely,\nSales Planning Department\nNEXTY Electronics Corporation","params":[{"id":"email","title":"Recipient email address","description":"Email address of the customer contact","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"Cc recipients","description":"Email addresses to receive a copy","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"Email subject","description":"Subject of the email","defaultValue":"P-003 車載 SoC (ADAS) 内示増への対応可否について","editable":true,"required":true}]}
</oraComms>
<oraComms>
{"title":"Request for production and delivery confirmation for P-003","shortDescription":"Draft email to Global Wafer requesting confirmation of the increased quantity and delivery schedule.","actionText":"Edit and send email","type":"email","content":"Dear Global Wafer,\n\nWe request confirmation of increased production and delivery for P-003, Automotive SoC (ADAS), in response to an increased customer forecast.\n\nRequested quantity: 300 units\nCurrent customer forecast: 260 units\nCurrent shortage: 280 units\nRequired delivery: As early as possible\n\nYour current response indicates that 200 units may be supplied by February 20, 2027, with the remaining quantity expected no earlier than March 10, 2027. Please confirm whether the full requested quantity of 300 units can be produced and provide the latest feasible delivery schedule, including the quantity and date for each delivery lot.\n\nPlease respond by January 16, 2027. We understand that the schedule remains subject to production capacity confirmation and is not yet a firm commitment.\n\nSincerely,\nSales Planning Department\nNEXTY Electronics Corporation","params":[{"id":"email","title":"Recipient email address","description":"Email address of the supplier contact","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"Cc recipients","description":"Email addresses to receive a copy","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"Email subject","description":"Subject of the email","defaultValue":"P-003 車載 SoC (ADAS) 増産および納期確認のお願い","editable":true,"required":true}]}
</oraComms>
```

## Verification Summary

| Verification | Status | Result |
| --- | --- | --- |
| Path assertions | PASSED | 7/7 passed |
| Semantic evaluation | PASSED | 2/2 passed |
| Workflow run checks | PASSED | 1/1 passed |
| Output checks | PASSED | 1/1 passed |


## Path Assertions

| Status | Assertion | Requirement | Node Code | Observed or Failure |
| --- | --- | --- | --- | --- |
| PASS | FETCH_CONTEXT executes | Must execute | FETCH_CONTEXT | Executed |
| PASS | ROUTE_STAGE executes | Must execute | ROUTE_STAGE | Executed |
| PASS | DRAFT_COMMUNICATIONS executes | Must execute | DRAFT_COMMUNICATIONS | Executed |
| PASS | BUILD_STARTUP_VIEW does not execute | Must not execute | BUILD_STARTUP_VIEW | Not executed |
| PASS | ANSWER_QUESTION does not execute | Must not execute | ANSWER_QUESTION | Not executed |
| PASS | SUMMARIZE_SITUATION does not execute | Must not execute | SUMMARIZE_SITUATION | Not executed |
| PASS | SUGGEST_ACTIONS does not execute | Must not execute | SUGGEST_ACTIONS | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `DRAFT_COMMUNICATIONS`
**Status:** passed
**Provider:** local
**Overall Score:** 4/5
**Minimum Score:** 4/5
**Summary:** oraComms で内示対応可否メールを提案し、顧客・仕入先の実データを反映している。本文は英語表記。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | oraComms 形式 | oraComms 要素が出力され、type が email、params に email/cc/subject が含まれる。 | oraComms が type=email で出力され、params に email/cc/subject を editable で含む。 |
| PASS | 内容がデータに基づく | 本文に対象の顧客名・商品・内示数量または不足数量が反映されている。 | 本文にフロンティアロボティクスの P-003（120→260個）、不足280個、仕入先の増産可否（200個／2027-02-20）が反映されている。 |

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

Workflow time: 13055 ms (sum of node times)
Test run time: 14179 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 13980 | 1557 | 15537 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 13980 | 1557 | 15537 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 10
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 13980 | 1557 | 2 | 5 | 10 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 13055 | 13006 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 13980 |
| outputTokens | 1557 |
| inputTokenCount | 13980 |
| outputTokenCount | 1557 |

## Test Data

Not applicable; live data source.

## Workflow Run

**Conversation ID:** workflow-test-init-communications-698ed59d-6494-4103-a5c3-d253eb83a75d
**Job ID:** 2e923551-ff13-4098-9f0a-49b591139dc8
**Finish Reason:** stop
**Raw Event Count:** 76

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| DRAFT_COMMUNICATIONS | NODE_START, NODE_END | yes | yes |


