# Workflow Test Suite Result

**Status:** PASSED
**Data Source:** live
**Evaluation:** hybrid
**Started:** 2026-12-30T03:49:07.718Z
**Finished:** 2026-12-30T04:54:26.747Z
**Total:** 5
**Passed:** 5
**Failed:** 0
**Needs Judge:** 0
**Total Workflow Time:** 38922 ms
**Token Data:** observed for 5/5 cases
**Input Tokens:** 81160
**Output Tokens:** 4655
**Total Tokens:** 85815
**AI Units:** 60 total (12 token units, 5/5 cases computed).
**Total AI Units:** 60
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\suite-result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\suite-result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\suite-result.html`
**Workflow Filter:** FORECAST_INCREASE_PLAN_PR
**Workflow Filters:** FORECAST_INCREASE_PLAN_PR

## Summary

Workflow test suite passed: 5/5 passed, 0 failed, 0 needs judge.
Filters: workflowCode=FORECAST_INCREASE_PLAN_PR, workflowCodes=FORECAST_INCREASE_PLAN_PR.

**Reports:**
- Workflow suite report: [suite-result.html](C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\suite-result.html)

**Metrics:**
- AI units: 60 total (12 token units, 5/5 cases computed).
- Latency: total workflow time 38.9s across 5/5 model-backed cases.

**Optimization:**
- Model optimization is available for this workflow. 5 passing tests exercise model-backed nodes.
- Next action: Run node-level model optimization sweep.
- Suggested prompt: Run the model optimization sweep for this workflow and summarize the best model placement per LLM node.
- Creates a fresh node-level sweep, runs every candidate profile, judges results, and generates the sweep report.
- The sweep reports recommendations only. Applying model changes requires a separate approval.
- Workflow-wide model comparison is also available.
- Suggested prompt: Run a workflow-level model optimization sweep.

Tests:
1. init-display | passed | InitDisplay app path
2. query | passed | Verify the workflow routes the Agentic App Query trigger context through its ded...
3. summary | passed | Verify the workflow routes the Agentic App Summary trigger context through its d...
4. init-actions | passed | InitActions app path
5. init-communications | passed | InitCommunications app path

## Detailed Cases

<details>
<summary>Show diagnostic case details</summary>

| Status | Workflow | Test | Purpose | Data | Evaluation | Deterministic | Judge | Test Data | Path | Duration | Workflow Time | Input Tokens | Output Tokens | Total Tokens | Model | AI Units | Warnings | Failure | Report |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PASSED | FORECAST_INCREASE_PLAN_PR | init-display | 内示増に基づく販売計画の更新と発注申請を支援する Agentic App 用ワークフローのアプリステージ応答を検証する。 | live | hybrid | passed: 9/9 checks | passed: score 4/5 |  | executes FETCH_CONTEXT, ROUTE_STAGE, BUILD_STARTUP_VIEW; skips ANSWER_QUESTION, SUMMARIZE_SITUATION, SUGGEST_ACTIONS, DRAFT_COMMUNICATIONS | 15715 ms | 11813 ms | 21109 | 1434 | 22543 | oci-agent/openai.gpt-5.6-luna | 15 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-display\result.html |
| PASSED | FORECAST_INCREASE_PLAN_PR | query | 内示増に基づく販売計画の更新と発注申請を支援する Agentic App 用ワークフローのアプリステージ応答を検証する。 | live | hybrid | passed: 9/9 checks | passed: score 5/5 |  | executes FETCH_CONTEXT, ROUTE_STAGE, ANSWER_QUESTION; skips BUILD_STARTUP_VIEW, SUMMARIZE_SITUATION, SUGGEST_ACTIONS, DRAFT_COMMUNICATIONS | 8109 ms | 6727 ms | 20677 | 858 | 21535 | oci-agent/openai.gpt-5.6-luna | 15 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\query\result.html |
| PASSED | FORECAST_INCREASE_PLAN_PR | summary | 内示増に基づく販売計画の更新と発注申請を支援する Agentic App 用ワークフローのアプリステージ応答を検証する。 | live | hybrid | passed: 9/9 checks | passed: score 5/5 |  | executes FETCH_CONTEXT, ROUTE_STAGE, SUMMARIZE_SITUATION; skips BUILD_STARTUP_VIEW, ANSWER_QUESTION, SUGGEST_ACTIONS, DRAFT_COMMUNICATIONS | 9918 ms | 2442 ms | 10317 | 215 | 10532 | oci-agent/openai.gpt-5.6-luna | 10 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\summary\result.html |
| PASSED | FORECAST_INCREASE_PLAN_PR | init-actions | 内示増に基づく販売計画の更新と発注申請を支援する Agentic App 用ワークフローのアプリステージ応答を検証する。 | live | hybrid | passed: 9/9 checks | passed: score 5/5 |  | executes FETCH_CONTEXT, ROUTE_STAGE, SUGGEST_ACTIONS; skips BUILD_STARTUP_VIEW, ANSWER_QUESTION, SUMMARIZE_SITUATION, DRAFT_COMMUNICATIONS | 6212 ms | 4885 ms | 15077 | 591 | 15668 | oci-agent/openai.gpt-5.6-luna | 10 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-actions\result.html |
| PASSED | FORECAST_INCREASE_PLAN_PR | init-communications | 内示増に基づく販売計画の更新と発注申請を支援する Agentic App 用ワークフローのアプリステージ応答を検証する。 | live | hybrid | passed: 9/9 checks | passed: score 4/5 |  | executes FETCH_CONTEXT, ROUTE_STAGE, DRAFT_COMMUNICATIONS; skips BUILD_STARTUP_VIEW, ANSWER_QUESTION, SUMMARIZE_SITUATION, SUGGEST_ACTIONS | 14179 ms | 13055 ms | 13980 | 1557 | 15537 | oci-agent/openai.gpt-5.6-luna | 10 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_increase_plan_pr\init-communications\result.html |

</details>
