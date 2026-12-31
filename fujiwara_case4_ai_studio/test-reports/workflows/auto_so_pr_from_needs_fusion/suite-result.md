# Workflow Test Suite Result

**Status:** PASSED
**Data Source:** file
**Evaluation:** hybrid
**Started:** 2026-12-30T22:54:01.972Z
**Finished:** 2026-12-30T22:54:43.046Z
**Total:** 3
**Passed:** 3
**Failed:** 0
**Needs Judge:** 0
**Total Workflow Time:** 23260 ms
**Token Data:** observed for 3/3 cases
**Input Tokens:** 5428
**Output Tokens:** 2741
**Total Tokens:** 8169
**AI Units:** 15 total (3 token units, 3/3 cases computed).
**Total AI Units:** 15
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\suite-result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\suite-result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\suite-result.html`
**Workflow Filter:** AUTO_SO_PR_FROM_NEEDS_FUSION
**Workflow Filters:** AUTO_SO_PR_FROM_NEEDS_FUSION

## Summary

Workflow test suite passed: 3/3 passed, 0 failed, 0 needs judge.
Filters: workflowCode=AUTO_SO_PR_FROM_NEEDS_FUSION, workflowCodes=AUTO_SO_PR_FROM_NEEDS_FUSION.

**Reports:**
- Workflow suite report: [suite-result.html](C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\suite-result.html)

**Metrics:**
- AI units: 15 total (3 token units, 3/3 cases computed).
- Latency: total workflow time 23.3s across 3/3 model-backed cases.

**Optimization:**
- Model optimization is available for this workflow. 3 passing tests exercise model-backed nodes.
- Next action: Run node-level model optimization sweep.
- Suggested prompt: Run the model optimization sweep for this workflow and summarize the best model placement per LLM node.
- Creates a fresh node-level sweep, runs every candidate profile, judges results, and generates the sweep report.
- The sweep reports recommendations only. Applying model changes requires a separate approval.
- Workflow-wide model comparison is also available.
- Suggested prompt: Run a workflow-level model optimization sweep.

Tests:
1. primary-path | passed | Record representative environment data once, replay it from the test file, and v...
2. check-ready-false-path | passed | Exercise the false branch of CHECK_READY and verify the workflow does not run th...
3. check-shortage-false-path | passed | Exercise the false branch of CHECK_SHORTAGE and verify the workflow does not run...

## Detailed Cases

<details>
<summary>Show diagnostic case details</summary>

| Status | Workflow | Test | Purpose | Data | Evaluation | Deterministic | Judge | Test Data | Path | Duration | Workflow Time | Input Tokens | Output Tokens | Total Tokens | Model | AI Units | Warnings | Failure | Report |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PASSED | AUTO_SO_PR_FROM_NEEDS_FUSION | primary-path | 顧客ニーズからFusionの得意先・品目・在庫・購買先情報を照合し、販売注文をFusionへ登録したうえで、在庫不足分の購買申請をFusionへ登録するワークフロー。 | file | hybrid | passed: 16/16 checks | passed: score 5/5 | record-now: model-compacted, model-compacted, raw, raw, model-compacted, model-compacted | executes EXTRACT_NEEDS, BUILD_QUERIES, FETCH_CUSTOMER, FETCH_ITEMS, FETCH_STOCK, FETCH_ASL, RESOLVE, CHECK_READY, CREATE_SALES_ORDER, CHECK_SHORTAGE, CREATE_PURCHASE_REQUEST, REPORT_RESULT; skips REPORT_ISSUES, REPORT_NO_SHORTAGE | 12363 ms | 9417 ms | 2450 | 1162 | 3612 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\primary-path\result.html |
| PASSED | AUTO_SO_PR_FROM_NEEDS_FUSION | check-ready-false-path | 顧客ニーズからFusionの得意先・品目・在庫・購買先情報を照合し、販売注文をFusionへ登録したうえで、在庫不足分の購買申請をFusionへ登録するワークフロー。 | file | hybrid | passed: 16/16 checks | passed: score 5/5 | model-generated: model-generated, model-compacted, raw, raw | executes EXTRACT_NEEDS, BUILD_QUERIES, FETCH_CUSTOMER, FETCH_ITEMS, FETCH_STOCK, FETCH_ASL, RESOLVE, CHECK_READY, REPORT_ISSUES; skips CREATE_SALES_ORDER, CHECK_SHORTAGE, CREATE_PURCHASE_REQUEST, REPORT_RESULT, REPORT_NO_SHORTAGE | 7192 ms | 5669 ms | 1261 | 621 | 1882 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-ready-false-path\result.html |
| PASSED | AUTO_SO_PR_FROM_NEEDS_FUSION | check-shortage-false-path | 顧客ニーズからFusionの得意先・品目・在庫・購買先情報を照合し、販売注文をFusionへ登録したうえで、在庫不足分の購買申請をFusionへ登録するワークフロー。 | file | hybrid | passed: 16/16 checks | passed: score 5/5 | model-generated: model-compacted, model-compacted, model-generated, raw, model-compacted | executes EXTRACT_NEEDS, BUILD_QUERIES, FETCH_CUSTOMER, FETCH_ITEMS, FETCH_STOCK, FETCH_ASL, RESOLVE, CHECK_READY, CREATE_SALES_ORDER, CHECK_SHORTAGE, REPORT_NO_SHORTAGE; skips REPORT_ISSUES, CREATE_PURCHASE_REQUEST, REPORT_RESULT | 9315 ms | 8174 ms | 1717 | 958 | 2675 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-shortage-false-path\result.html |

</details>
