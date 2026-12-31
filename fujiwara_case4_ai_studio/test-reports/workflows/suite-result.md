# Workflow Test Suite Result

**Status:** PASSED
**Data Source:** file
**Evaluation:** hybrid
**Started:** 2026-12-30T22:54:01.972Z
**Finished:** 2026-12-31T04:53:19.322Z
**Total:** 8
**Passed:** 8
**Failed:** 0
**Needs Judge:** 0
**Total Workflow Time:** 47985 ms
**Token Data:** observed for 8/8 cases
**Input Tokens:** 13232
**Output Tokens:** 6133
**Total Tokens:** 19365
**AI Units:** 40 total (8 token units, 8/8 cases computed).
**Total AI Units:** 40
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\suite-result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\suite-result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\suite-result.html`

## Summary

Workflow test suite passed: 8/8 passed, 0 failed, 0 needs judge.

**Reports:**
- Workflow suite report: [suite-result.html](C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\suite-result.html)

**Metrics:**
- AI units: 40 total (8 token units, 8/8 cases computed).
- Latency: total workflow time 48.0s across 8/8 model-backed cases.

**Optimization:**
- Model optimization is available for this workflow. 8 passing tests exercise model-backed nodes.
- Next action: Run node-level model optimization sweep.
- Suggested prompt: Run the model optimization sweep for this workflow and summarize the best model placement per LLM node.
- Creates a fresh node-level sweep, runs every candidate profile, judges results, and generates the sweep report.
- The sweep reports recommendations only. Applying model changes requires a separate approval.
- Workflow-wide model comparison is also available.
- Suggested prompt: Run a workflow-level model optimization sweep.

Tests:
1. primary-path | passed | Record representative environment data once, replay it from the test file, and v...
2. primary-path | passed | 購買申請 381718 について仕入先から既に納期回答（2027-02-15）を受け取っている場合に、Fusionの購買申請と照合し、回答納期と希望納期との比較...
3. check-pr-found-false-path | passed | 指定された購買申請番号がFusionで見つからない場合、納期確認依頼を作成せず未検出である旨と次のアクションを報告することを検証する。
4. check-ready-false-path | passed | Exercise the false branch of CHECK_READY and verify the workflow does not run th...
5. check-supplier-reply-false-path | passed | Exercise the false branch of CHECK_SUPPLIER_REPLY and verify the workflow does n...
6. check-supplier-true-path | passed | Exercise the True path of CHECK_SUPPLIER and verify branch-specific downstream b...
7. check-shortage-false-path | passed | Exercise the false branch of CHECK_SHORTAGE and verify the workflow does not run...
8. check-supplier-false-path | passed | Exercise the false branch of CHECK_SUPPLIER and verify the workflow does not run...

## Detailed Cases

<details>
<summary>Show diagnostic case details</summary>

| Status | Workflow | Test | Purpose | Data | Evaluation | Deterministic | Judge | Test Data | Path | Duration | Workflow Time | Input Tokens | Output Tokens | Total Tokens | Model | AI Units | Warnings | Failure | Report |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PASSED | AUTO_SO_PR_FROM_NEEDS_FUSION | primary-path | 顧客ニーズからFusionの得意先・品目・在庫・購買先情報を照合し、販売注文をFusionへ登録したうえで、在庫不足分の購買申請をFusionへ登録するワークフロー。 | file | hybrid | passed: 16/16 checks | passed: score 5/5 | record-now: model-compacted, model-compacted, raw, raw, model-compacted, model-compacted | executes EXTRACT_NEEDS, BUILD_QUERIES, FETCH_CUSTOMER, FETCH_ITEMS, FETCH_STOCK, FETCH_ASL, RESOLVE, CHECK_READY, CREATE_SALES_ORDER, CHECK_SHORTAGE, CREATE_PURCHASE_REQUEST, REPORT_RESULT; skips REPORT_ISSUES, REPORT_NO_SHORTAGE | 12363 ms | 9417 ms | 2450 | 1162 | 3612 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\primary-path\result.html |
| PASSED | PR_DELIVERY_CONFIRMATION | primary-path | 仕入先が既に納期回答（回答納期 2027-02-15）を返している購買申請 381718 について、回答納期と希望納期との比較を報告する一次経路を検証する。 | file | hybrid | passed: 17/17 checks | passed: score 5/5 | record-now: model-compacted, raw | executes EXTRACT_REQUEST, BUILD_QUERY, FETCH_PR, RESOLVE_PR, CHECK_PR_FOUND, FETCH_ASL, RESOLVE_ASL, CHECK_SUPPLIER_REPLY, REPORT_SUPPLIER_REPLY; skips REPORT_NOT_FOUND, CHECK_SUPPLIER, FETCH_CONTACTS, BUILD_INQUIRY, REPORT_INQUIRY, REPORT_MISSING | 6253 ms | 4336 ms | 1540 | 619 | 2159 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\pr_delivery_confirmation\primary-path\result.html |
| PASSED | PR_DELIVERY_CONFIRMATION | check-pr-found-false-path | 購買申請をFusionから取得し、仕入先・仕入先担当者と照合して納期確認依頼文（下書き）を作成するワークフロー。 | file | hybrid | passed: 17/17 checks | passed: score 5/5 | model-generated: model-generated | executes EXTRACT_REQUEST, BUILD_QUERY, FETCH_PR, RESOLVE_PR, CHECK_PR_FOUND, REPORT_NOT_FOUND; skips FETCH_ASL, RESOLVE_ASL, CHECK_SUPPLIER_REPLY, REPORT_SUPPLIER_REPLY, CHECK_SUPPLIER, FETCH_CONTACTS, BUILD_INQUIRY, REPORT_INQUIRY, REPORT_MISSING | 2927 ms | 1954 ms | 951 | 154 | 1105 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\pr_delivery_confirmation\check-pr-found-false-path\result.html |
| PASSED | AUTO_SO_PR_FROM_NEEDS_FUSION | check-ready-false-path | 顧客ニーズからFusionの得意先・品目・在庫・購買先情報を照合し、販売注文をFusionへ登録したうえで、在庫不足分の購買申請をFusionへ登録するワークフロー。 | file | hybrid | passed: 16/16 checks | passed: score 5/5 | model-generated: model-generated, model-compacted, raw, raw | executes EXTRACT_NEEDS, BUILD_QUERIES, FETCH_CUSTOMER, FETCH_ITEMS, FETCH_STOCK, FETCH_ASL, RESOLVE, CHECK_READY, REPORT_ISSUES; skips CREATE_SALES_ORDER, CHECK_SHORTAGE, CREATE_PURCHASE_REQUEST, REPORT_RESULT, REPORT_NO_SHORTAGE | 7192 ms | 5669 ms | 1261 | 621 | 1882 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-ready-false-path\result.html |
| PASSED | PR_DELIVERY_CONFIRMATION | check-supplier-reply-false-path | 購買申請をFusionから取得し、仕入先の納期回答がある場合は回答納期を報告し、未回答の場合は納期確認依頼文（下書き）を作成するワークフロー。 | file | hybrid | passed: 17/17 checks | passed: score 5/5 | record-now: model-compacted, raw, model-compacted | executes EXTRACT_REQUEST, BUILD_QUERY, FETCH_PR, RESOLVE_PR, CHECK_PR_FOUND, FETCH_ASL, RESOLVE_ASL, CHECK_SUPPLIER_REPLY, CHECK_SUPPLIER, FETCH_CONTACTS, BUILD_INQUIRY, REPORT_INQUIRY; skips REPORT_NOT_FOUND, REPORT_SUPPLIER_REPLY, REPORT_MISSING | 6746 ms | 5572 ms | 1799 | 812 | 2611 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\pr_delivery_confirmation\check-supplier-reply-false-path\result.html |
| PASSED | PR_DELIVERY_CONFIRMATION | check-supplier-true-path | 購買申請をFusionから取得し、仕入先の納期回答がある場合は回答納期を報告し、未回答の場合は納期確認依頼文（下書き）を作成するワークフロー。 | file | hybrid | passed: 17/17 checks | passed: score 5/5 | record-now: model-compacted, raw, model-compacted | executes EXTRACT_REQUEST, BUILD_QUERY, FETCH_PR, RESOLVE_PR, CHECK_PR_FOUND, FETCH_ASL, RESOLVE_ASL, CHECK_SUPPLIER_REPLY, CHECK_SUPPLIER, FETCH_CONTACTS, BUILD_INQUIRY, REPORT_INQUIRY; skips REPORT_NOT_FOUND, REPORT_SUPPLIER_REPLY, REPORT_MISSING | 7274 ms | 6218 ms | 1829 | 884 | 2713 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\pr_delivery_confirmation\check-supplier-true-path\result.html |
| PASSED | AUTO_SO_PR_FROM_NEEDS_FUSION | check-shortage-false-path | 顧客ニーズからFusionの得意先・品目・在庫・購買先情報を照合し、販売注文をFusionへ登録したうえで、在庫不足分の購買申請をFusionへ登録するワークフロー。 | file | hybrid | passed: 16/16 checks | passed: score 5/5 | model-generated: model-compacted, model-compacted, model-generated, raw, model-compacted | executes EXTRACT_NEEDS, BUILD_QUERIES, FETCH_CUSTOMER, FETCH_ITEMS, FETCH_STOCK, FETCH_ASL, RESOLVE, CHECK_READY, CREATE_SALES_ORDER, CHECK_SHORTAGE, REPORT_NO_SHORTAGE; skips REPORT_ISSUES, CREATE_PURCHASE_REQUEST, REPORT_RESULT | 9315 ms | 8174 ms | 1717 | 958 | 2675 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\auto_so_pr_from_needs_fusion\check-shortage-false-path\result.html |
| PASSED | PR_DELIVERY_CONFIRMATION | check-supplier-false-path | 購買申請をFusionから取得し、仕入先の納期回答がある場合は回答納期を報告し、未回答の場合は納期確認依頼文（下書き）を作成するワークフロー。 | file | hybrid | passed: 17/17 checks | passed: score 5/5 | baseline-replay: model-compacted, raw | executes EXTRACT_REQUEST, BUILD_QUERY, FETCH_PR, RESOLVE_PR, CHECK_PR_FOUND, FETCH_ASL, RESOLVE_ASL, CHECK_SUPPLIER_REPLY, CHECK_SUPPLIER, REPORT_MISSING; skips REPORT_NOT_FOUND, REPORT_SUPPLIER_REPLY, FETCH_CONTACTS, BUILD_INQUIRY, REPORT_INQUIRY | 7585 ms | 6645 ms | 1685 | 923 | 2608 | oci-agent/openai.gpt-5.6-luna | 5 |  |  | C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case4_ai_studio\test-reports\workflows\pr_delivery_confirmation\check-supplier-false-path\result.html |

</details>
