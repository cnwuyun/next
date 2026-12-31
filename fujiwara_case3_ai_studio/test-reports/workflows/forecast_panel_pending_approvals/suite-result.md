# Workflow Test Suite Result

**Status:** PASSED
**Data Source:** file
**Evaluation:** hybrid
**Started:** 2026-12-30T05:00:20.440Z
**Finished:** 2026-12-30T05:01:18.409Z
**Total:** 5
**Passed:** 5
**Failed:** 0
**Needs Judge:** 0
**Total Workflow Time:** 44608 ms
**Token Data:** observed for 5/5 cases
**Input Tokens:** 79706
**Output Tokens:** 5576
**Total Tokens:** 85282
**AI Units:** 60 total (12 token units, 5/5 cases computed).
**Total AI Units:** 60
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\suite-result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\suite-result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\suite-result.html`
**Workflow Filter:** FORECAST_PANEL_PENDING_APPROVALS
**Workflow Filters:** FORECAST_PANEL_PENDING_APPROVALS

## Summary

Workflow test suite passed: 5/5 passed, 0 failed, 0 needs judge.
Filters: workflowCode=FORECAST_PANEL_PENDING_APPROVALS, workflowCodes=FORECAST_PANEL_PENDING_APPROVALS.

**Reports:**
- Workflow suite report: [suite-result.html](C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\suite-result.html)

**Metrics:**
- AI units: 60 total (12 token units, 5/5 cases computed).
- Latency: total workflow time 44.6s across 5/5 model-backed cases.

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
| PASSED | FORECAST_PANEL_PENDING_APPROVALS | init-display | 内示管理 Agentic アプリのパネル専用ワークフローのアプリステージ応答を検証する。 | file | hybrid | passed: 9/9 checks | passed: score 5/5 | model-generated:  | executes FETCH_CONTEXT, ROUTE_STAGE, BUILD_STARTUP_VIEW; skips ANSWER_QUESTION, SUMMARIZE_SITUATION, SUGGEST_ACTIONS, DRAFT_COMMUNICATIONS | 11955 ms | 6733 ms | 20867 | 736 | 21603 | oci-agent/openai.gpt-5.6-luna | 15 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\init-display\result.html |
| PASSED | FORECAST_PANEL_PENDING_APPROVALS | query | 内示管理 Agentic アプリのパネル専用ワークフローのアプリステージ応答を検証する。 | file | hybrid | passed: 9/9 checks | passed: score 5/5 | model-generated:  | executes FETCH_CONTEXT, ROUTE_STAGE, ANSWER_QUESTION; skips BUILD_STARTUP_VIEW, SUMMARIZE_SITUATION, SUGGEST_ACTIONS, DRAFT_COMMUNICATIONS | 10792 ms | 8431 ms | 20669 | 1206 | 21875 | oci-agent/openai.gpt-5.6-luna | 15 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\query\result.html |
| PASSED | FORECAST_PANEL_PENDING_APPROVALS | summary | 内示管理 Agentic アプリのパネル専用ワークフローのアプリステージ応答を検証する。 | file | hybrid | passed: 9/9 checks | passed: score 5/5 | model-generated:  | executes FETCH_CONTEXT, ROUTE_STAGE, SUMMARIZE_SITUATION; skips BUILD_STARTUP_VIEW, ANSWER_QUESTION, SUGGEST_ACTIONS, DRAFT_COMMUNICATIONS | 4400 ms | 2483 ms | 10317 | 251 | 10568 | oci-agent/openai.gpt-5.6-luna | 10 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\summary\result.html |
| PASSED | FORECAST_PANEL_PENDING_APPROVALS | init-actions | 内示管理 Agentic アプリのパネル専用ワークフローのアプリステージ応答を検証する。 | file | hybrid | passed: 9/9 checks | passed: score 5/5 | model-generated:  | executes FETCH_CONTEXT, ROUTE_STAGE, SUGGEST_ACTIONS; skips BUILD_STARTUP_VIEW, ANSWER_QUESTION, SUMMARIZE_SITUATION, DRAFT_COMMUNICATIONS | 13111 ms | 11323 ms | 14475 | 1415 | 15890 | oci-agent/openai.gpt-5.6-luna | 10 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\init-actions\result.html |
| PASSED | FORECAST_PANEL_PENDING_APPROVALS | init-communications | 内示管理 Agentic アプリのパネル専用ワークフローのアプリステージ応答を検証する。 | file | hybrid | passed: 9/9 checks | passed: score 5/5 | model-generated:  | executes FETCH_CONTEXT, ROUTE_STAGE, DRAFT_COMMUNICATIONS; skips BUILD_STARTUP_VIEW, ANSWER_QUESTION, SUMMARIZE_SITUATION, SUGGEST_ACTIONS | 17510 ms | 15638 ms | 13378 | 1968 | 15346 | oci-agent/openai.gpt-5.6-luna | 10 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\init-communications\result.html |

</details>
