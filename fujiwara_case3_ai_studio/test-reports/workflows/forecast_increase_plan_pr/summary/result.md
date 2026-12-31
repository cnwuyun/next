# Workflow Test Result: summary

**Status:** PASSED
**Workflow:** FORECAST_INCREASE_PLAN_PR (DRAFT v94539168)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App Summary trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** live
**Evaluation:** hybrid
**Workflow Time:** 2442 ms (sum of node times)
**Test Run Time:** 9918 ms
**Test File:** `test/workflows/forecast_increase_plan_pr/summary.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\summary\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\summary\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\summary\result.html`

## Test Intent

**Type:** sync-plan app-stage
**Intent:** Verify the workflow routes the Agentic App Summary trigger context through its dedicated app-stage path and returns the expected app-stage output.

## Invocation

**Message:** `内示対応の状況を要約して。`
**Trigger Type:** app
**Single Turn:** no

```json
{
  "appHint": "Summary",
  "OraUserContext": "",
  "OraAppContext": ""
}
```

## Final Output

```text
内示は3件増加し、最も影響が大きいのはセイワ電子工業株式会社向け基板対基板コネクタの4,000個増です。不足品目数は8件で決裁が必要な件数は3件、承認待ち購買申請は2件・合計1,280万円です。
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
| PASS | SUMMARIZE_SITUATION executes | Must execute | SUMMARIZE_SITUATION | Executed |
| PASS | BUILD_STARTUP_VIEW does not execute | Must not execute | BUILD_STARTUP_VIEW | Not executed |
| PASS | ANSWER_QUESTION does not execute | Must not execute | ANSWER_QUESTION | Not executed |
| PASS | SUGGEST_ACTIONS does not execute | Must not execute | SUGGEST_ACTIONS | Not executed |
| PASS | DRAFT_COMMUNICATIONS does not execute | Must not execute | DRAFT_COMMUNICATIONS | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `SUMMARIZE_SITUATION`
**Status:** passed
**Provider:** local
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** 内示増3件・不足8SKU・決裁要3件・承認待ち2件／1,280万円を日本語で正確に要約している。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | 要約は SUMMARIZE_SITUATION のデータのみを根拠とし、他ステージは実行されていない。 |
| PASS | 要約の観点を満たす | 内示増件数・不足SKU数・決裁必要件数・承認待ち件数と金額に言及している。 | 内示増3件（最大は基板対基板コネクタ +4,000個）、不足SKU 8件・決裁要3件、承認待ち2件・1,280万円に言及している。 |
| PASS | 推測値がない | データに存在しない数値や対象を作り出していない。 | 記載数値は内蔵データと一致し、創作された対象はない。日本語で出力されている。 |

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

Workflow time: 2442 ms (sum of node times)
Test run time: 9918 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 10317 | 215 | 10532 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| SUMMARIZE_SITUATION | 10317 | 215 | 10532 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 10
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 10317 | 215 | 2 | 5 | 10 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| SUMMARIZE_SITUATION | 2442 | 2401 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 10317 |
| outputTokens | 215 |
| inputTokenCount | 10317 |
| outputTokenCount | 215 |

## Test Data

Not applicable; live data source.

## Workflow Run

**Conversation ID:** workflow-test-summary-3c88c517-96df-46ac-8806-0bdd4b8d219b
**Job ID:** 4d90fe21-0ba6-40c7-90c8-6333ebb22943
**Finish Reason:** stop
**Raw Event Count:** 16

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| SUMMARIZE_SITUATION | NODE_START, NODE_END | yes | yes |


