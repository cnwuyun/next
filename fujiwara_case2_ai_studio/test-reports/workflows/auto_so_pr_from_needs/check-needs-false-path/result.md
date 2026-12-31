# Workflow Test Result: check-needs-false-path

**Status:** PASSED
**Workflow:** AUTO_SO_PR_FROM_NEEDS (DRAFT v94533519)
**Scenario:** sync-plan branch-path
**Test Intent:** Exercise the false branch of CHECK_NEEDS and verify the workflow does not run the true-branch data/LLM path.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 8931 ms (sum of node times)
**Test Run Time:** 11719 ms
**Test File:** `test/workflows/auto_so_pr_from_needs/check-needs-false-path.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\check-needs-false-path\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\check-needs-false-path\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case2_ai_studio\test-reports\workflows\auto_so_pr_from_needs\check-needs-false-path\result.html`

## Test Intent

**Type:** sync-plan branch-path
**Intent:** Exercise the false branch of CHECK_NEEDS and verify the workflow does not run the true-branch data/LLM path.

## Invocation

**Message:** `車載リレーを3000個、急ぎで手配できますか。納期は来月前半でお願いします。`
**Trigger Type:** chat
**Single Turn:** no

## Final Output

```text
# 販売注文を作成できませんでした

未解決の事項：
- 顧客名（会社名）が特定できていません。販売先の正式名称を確認してください。
- 納期「来月前半」が具体的な日付ではありません。希望納期を年月日で指定してください。
- 商品の在庫状況は「注意」です。現在の在庫は確保済みではないため、納期に間に合うか確認が必要です。

依頼文から読み取れた内容：
- 顧客名：未指定
- 商品名：車載リレー 12V
- 数量：3,000個
- 希望納期：来月前半
- 備考：急ぎ

担当者が追記・修正する事項：
1. 販売先の顧客名（会社名）を正式名称で追記してください。
2. 希望納期を具体的な年月日で指定してください。
3. 在庫・調達状況を確認し、納期を確定してください。

顧客名が未特定のため、販売注文を登録できませんでした。販売注文および購買申請は作成していません。
```

## Verification Summary

| Verification | Status | Result |
| --- | --- | --- |
| Path assertions | PASSED | 9/9 passed |
| Semantic evaluation | PASSED | 5/5 passed |
| Workflow run checks | PASSED | 1/1 passed |
| Output checks | PASSED | 1/1 passed |


## Path Assertions

| Status | Assertion | Requirement | Node Code | Observed or Failure |
| --- | --- | --- | --- | --- |
| PASS | EXTRACT_NEEDS executes | Must execute | EXTRACT_NEEDS | Executed |
| PASS | MATCH_PRODUCTS executes | Must execute | MATCH_PRODUCTS | Executed |
| PASS | CHECK_NEEDS executes | Must execute | CHECK_NEEDS | Executed |
| PASS | REPORT_ISSUES executes | Must execute | REPORT_ISSUES | Executed |
| PASS | CREATE_SALES_ORDER does not execute | Must not execute | CREATE_SALES_ORDER | Not executed |
| PASS | CHECK_SHORTAGE does not execute | Must not execute | CHECK_SHORTAGE | Not executed |
| PASS | CREATE_PURCHASE_REQUESTS does not execute | Must not execute | CREATE_PURCHASE_REQUESTS | Not executed |
| PASS | REPORT_RESULT does not execute | Must not execute | REPORT_RESULT | Not executed |
| PASS | REPORT_NO_SHORTAGE does not execute | Must not execute | REPORT_NO_SHORTAGE | Not executed |


## Semantic Evaluation

**Judge Contract:** model-authored
**Terminal Output Owner:** `REPORT_ISSUES`
**Status:** passed
**Provider:** local
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** 顧客名が特定できない依頼に対し、販売注文・購買申請を作成せず、未解決事項・読み取れた内容・追記すべき事項を整理して返している。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | 商品（車載リレー 12V）、数量3,000個、備考「急ぎ」、納期「来月前半」は依頼文と一致し、在庫「注意」もマスタ照合結果に基づく。 |
| PASS | 注文・購買申請を作成していない | 販売注文も購買申請も作成していないことが明記されている。 | 「販売注文および購買申請は、いずれも作成していません。」と明記されている。 |
| PASS | 不足項目が示されている | 顧客名が特定できないことが未解決事項として示されている。 | 未解決事項の筆頭に「顧客名（会社名）が特定できません。」と示されている。 |
| PASS | 読み取れた範囲が示されている | 依頼文から読み取れた商品（車載リレー）と数量（3,000個）が示されている。 | 「依頼文から読み取れた内容」に 車載リレー 12V、3,000個 が示されている。 |
| PASS | 追記・修正すべき点が示されている | 担当者が顧客名（必要に応じて希望納期）を追記すべきことが具体的に示されている。 | 販売先の正式名称の追記、希望納期の具体日付への修正、顧客登録情報の確認、納期確定後の再確認が番号付きで示されている。 |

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

Workflow time: 8931 ms (sum of node times)
Test run time: 11719 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 1094 | 816 | 1910 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| EXTRACT_NEEDS | 637 | 539 | 1176 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |
| REPORT_ISSUES | 457 | 277 | 734 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 5
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 2 | 1094 | 816 | 1 | 5 | 5 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| EXTRACT_NEEDS | 6187 | 6151 | 1 runtime detail; see JSON report |
| REPORT_ISSUES | 2744 | 2716 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna"; "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 637; 457 |
| outputTokens | 539; 277 |
| inputTokenCount | 1094 |
| outputTokenCount | 816 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-check-needs-false-path-6a192381-b52c-4842-a0bc-ccc8321d5c37
**Job ID:** 70228cd1-e956-4e3e-ac6c-32db575dc58f
**Finish Reason:** stop
**Raw Event Count:** 35

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| EXTRACT_NEEDS | NODE_START, NODE_END | yes | yes |
| MATCH_PRODUCTS | NODE_EXECUTED | yes | yes |
| CHECK_NEEDS | NODE_EXECUTED | yes | yes |
| REPORT_ISSUES | NODE_START, NODE_END | yes | yes |


