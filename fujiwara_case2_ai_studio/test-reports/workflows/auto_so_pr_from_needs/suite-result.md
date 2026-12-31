# Workflow Test Suite Result

**Status:** PASSED
**Data Source:** file
**Evaluation:** hybrid
**Started:** 2026-12-30T03:23:21.615Z
**Finished:** 2026-12-30T03:23:51.608Z
**Total:** 3
**Passed:** 3
**Failed:** 0
**Needs Judge:** 0
**Total Workflow Time:** 21660 ms
**Token Data:** observed for 3/3 cases
**Input Tokens:** 4895
**Output Tokens:** 2311
**Total Tokens:** 7206
**AI Units:** 15 total (3 token units, 3/3 cases computed).
**Total AI Units:** 15
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\suite-result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\suite-result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\suite-result.html`
**Workflow Filter:** AUTO_SO_PR_FROM_NEEDS
**Workflow Filters:** AUTO_SO_PR_FROM_NEEDS

## Summary

Workflow test suite passed: 3/3 passed, 0 failed, 0 needs judge.
Filters: workflowCode=AUTO_SO_PR_FROM_NEEDS, workflowCodes=AUTO_SO_PR_FROM_NEEDS.

**Reports:**
- Workflow suite report: [suite-result.html](C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\suite-result.html)

**Metrics:**
- AI units: 15 total (3 token units, 3/3 cases computed).
- Latency: total workflow time 21.7s across 3/3 model-backed cases.

**Optimization:**
- Model optimization is available for this workflow. 3 passing tests exercise model-backed nodes.
- Next action: Run node-level model optimization sweep.
- Suggested prompt: Run the model optimization sweep for this workflow and summarize the best model placement per LLM node.
- Creates a fresh node-level sweep, runs every candidate profile, judges results, and generates the sweep report.
- The sweep reports recommendations only. Applying model changes requires a separate approval.
- Workflow-wide model comparison is also available.
- Suggested prompt: Run a workflow-level model optimization sweep.

Tests:
1. primary-path | passed | Verify the primary workflow path and final output.
2. check-needs-false-path | passed | Exercise the false branch of CHECK_NEEDS and verify the workflow does not run th...
3. check-shortage-false-path | passed | Exercise the false branch of CHECK_SHORTAGE and verify the workflow does not run...

## Detailed Cases

<details>
<summary>Show diagnostic case details</summary>

| Status | Workflow | Test | Purpose | Data | Evaluation | Deterministic | Judge | Test Data | Path | Duration | Workflow Time | Input Tokens | Output Tokens | Total Tokens | Model | AI Units | Warnings | Failure | Report |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PASSED | AUTO_SO_PR_FROM_NEEDS | primary-path | 顧客ニーズから販売注文ドラフトと、在庫不足分の購買申請ドラフト（仕入先ごと）が生成されることを検証する。 | file | hybrid | passed: 11/11 checks | passed: score 5/5 | model-generated:  | executes EXTRACT_NEEDS, MATCH_PRODUCTS, CHECK_NEEDS, CREATE_SALES_ORDER, CHECK_SHORTAGE, CREATE_PURCHASE_REQUESTS, REPORT_RESULT; skips REPORT_ISSUES, REPORT_NO_SHORTAGE | 10892 ms | 7242 ms | 2318 | 889 | 3207 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\primary-path\result.html |
| PASSED | AUTO_SO_PR_FROM_NEEDS | check-needs-false-path | 顧客名が無い依頼では販売注文を作成せず、確認事項を返すことを検証する。 | file | hybrid | passed: 11/11 checks | passed: score 5/5 | model-generated:  | executes EXTRACT_NEEDS, MATCH_PRODUCTS, CHECK_NEEDS, REPORT_ISSUES; skips CREATE_SALES_ORDER, CHECK_SHORTAGE, CREATE_PURCHASE_REQUESTS, REPORT_RESULT, REPORT_NO_SHORTAGE | 11719 ms | 8931 ms | 1094 | 816 | 1910 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\check-needs-false-path\result.html |
| PASSED | AUTO_SO_PR_FROM_NEEDS | check-shortage-false-path | 在庫が足りている依頼では販売注文のみを作成し、購買申請を作成しないことを検証する。 | file | hybrid | passed: 11/11 checks | passed: score 5/5 | model-generated:  | executes EXTRACT_NEEDS, MATCH_PRODUCTS, CHECK_NEEDS, CREATE_SALES_ORDER, CHECK_SHORTAGE, REPORT_NO_SHORTAGE; skips REPORT_ISSUES, CREATE_PURCHASE_REQUESTS, REPORT_RESULT | 7328 ms | 5487 ms | 1483 | 606 | 2089 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\check-shortage-false-path\result.html |

</details>
