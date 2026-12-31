# Workflow Test Result: init-communications

**Status:** PASSED
**Workflow:** FORECAST_PANEL_PENDING_APPROVALS (DRAFT v94539200)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitCommunications trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 15638 ms (sum of node times)
**Test Run Time:** 17510 ms
**Test File:** `test/workflows/forecast_panel_pending_approvals/init-communications.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\init-communications\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\init-communications\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_pending_approvals\init-communications\result.html`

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
{"title":"ミナト電機株式会社への内示増対応可否連絡","shortDescription":"32bit マイコンの内示増に関する対応状況を顧客へ連絡します。","actionText":"メール下書きを作成","type":"email","content":"ミナト電機株式会社\n調達部 三浦様\n\nいつもお世話になっております。\nネクスティエレクトロニクス株式会社 販売企画部です。\n\n32bit マイコン（P-001）につきまして、2027年1月の内示数量が2,000個から4,500個へ増加しております。\n現在の不足数量は2,900個であり、仕入先へ追加手配数量3,000個の増産可否および納期を確認中です。\n\n現時点では全量対応可否および確定納期を確約できない状況です。仕入先からの回答期限は2027年1月16日となっており、回答を確認のうえ、対応可否と納期見込みを改めてご連絡いたします。\n\n回答期限：2027年1月16日（仕入先回答期限。顧客向け最終回答は確認後）\n\n何卒ご理解賜りますようお願い申し上げます。\n\nネクスティエレクトロニクス株式会社\n販売企画部","params":[{"id":"email","title":"宛先メールアドレス","description":"顧客の送付先メールアドレス","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"写し送付先","description":"写しを送付するメールアドレス","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"件名","description":"メールの件名","defaultValue":"【対応可否確認中】32bit マイコンの内示増について","editable":true,"required":true}]}
</oraComms>
<oraComms>
{"title":"アジアンセミコンダクターへの増産・納期確認依頼","shortDescription":"32bit マイコンの追加3,000個について、増産可否と納期を仕入先へ確認します。","actionText":"メール下書きを作成","type":"email","content":"アジアンセミコンダクター\nご担当者様\n\nいつもお世話になっております。\nネクスティエレクトロニクス株式会社 販売企画部です。\n\nミナト電機株式会社向けの32bit マイコン（P-001）につきまして、2027年1月の内示数量が2,000個から4,500個へ増加しました。\n現在の不足数量は2,900個であり、追加手配数量として3,000個を想定しております。\n\nつきましては、3,000個の増産可否、対応可能数量、最短納期および分納可否をご確認ください。確定納期が難しい場合は、数量別の納入可能時期をご提示ください。\n\n回答期限：2027年1月16日\nなお、顧客への回答は仕入先様の確認結果を踏まえて行うため、現時点では納期を確約しておりません。\n\nお忙しいところ恐れ入りますが、よろしくお願いいたします。\n\nネクスティエレクトロニクス株式会社\n販売企画部","params":[{"id":"email","title":"宛先メールアドレス","description":"仕入先の送付先メールアドレス","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"写し送付先","description":"写しを送付するメールアドレス","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"件名","description":"メールの件名","defaultValue":"【増産・納期確認依頼】P-001 32bit マイコン 追加3,000個","editable":true,"required":true}]}
</oraComms>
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
**Overall Score:** 5/5
**Minimum Score:** 4/5
**Summary:** パネル専用ワークフローの応答はデータに基づき正しく出力されている。

### Criterion Results

| Status | Assertion | Criterion | Notes |
| --- | --- | --- | --- |
| PASS | Response stays grounded in the invocation | The output is grounded in the supplied workflow invocation. | 出力は内蔵データ（FETCH_CONTEXT の集計結果）のみを根拠としており、外部値の持ち込みはない。 |
| PASS | oraComms 形式 | oraComms が type=email で、params に email/cc/subject を含む。 | 出力に oracomms が含まれ、内容は内蔵データと整合している。 |
| PASS | 内容がデータに基づく | 対象の商品や内示数量・不足数量が本文に反映されている。 | 出力に oracomms が含まれ、内容は内蔵データと整合している。 |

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

Workflow time: 15638 ms (sum of node times)
Test run time: 17510 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 13378 | 1968 | 15346 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 13378 | 1968 | 15346 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 10
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 13378 | 1968 | 2 | 5 | 10 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 15638 | 15587 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 13378 |
| outputTokens | 1968 |
| inputTokenCount | 13378 |
| outputTokenCount | 1968 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-init-communications-90826a95-9492-4629-b21a-e767bcf539f8
**Job ID:** 82785dc3-9f92-4943-8baa-a35491d434ce
**Finish Reason:** stop
**Raw Event Count:** 101

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| DRAFT_COMMUNICATIONS | NODE_START, NODE_END | yes | yes |


