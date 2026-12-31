# Workflow Test Result: init-communications

**Status:** PASSED
**Workflow:** FORECAST_PANEL_SHORTAGE_ALERTS (DRAFT v94539233)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitCommunications trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 12018 ms (sum of node times)
**Test Run Time:** 14432 ms
**Test File:** `test/workflows/forecast_panel_shortage_alerts/init-communications.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_shortage_alerts\init-communications\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_shortage_alerts\init-communications\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_shortage_alerts\init-communications\result.html`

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
<oraComms>{"title":"ミナト電機株式会社への内示増対応可否連絡","shortDescription":"32bit マイコンの内示増について、仕入先確認中であることと回答予定を連絡します。","actionText":"メール下書きを作成","type":"email","content":"ミナト電機株式会社\n調達部 三浦様\n\nいつもお世話になっております。\n\n2027年1月分の32bit マイコンにつきまして、内示数量が2,000個から4,500個へ増加しております。\n現時点では、不足数量2,900個が見込まれており、仕入先へ増産可否および納期を確認中です。\n\n回答期限は、仕入先の回答期限である2027年1月16日を目安としておりますが、確定納期をお約束するものではございません。確認結果が判明次第、改めてご連絡いたします。\n\n何卒ご理解賜りますようお願い申し上げます。\n\nネクスティエレクトロニクス株式会社\n販売企画部","params":[{"id":"email","title":"宛先","description":"送信先のメールアドレス","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"写し","description":"写し送付先のメールアドレス","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"件名","description":"メールの件名","defaultValue":"2027年1月分 32bit マイコン内示増への対応可否について","editable":true,"required":true}]}</oraComms>
<oraComms>{"title":"アジアンセミコンダクターへの増産・納期確認依頼","shortDescription":"32bit マイコン3,000個について、増産可否と納期の確認を依頼します。","actionText":"メール下書きを作成","type":"email","content":"アジアンセミコンダクター\nご担当者様\n\nいつもお世話になっております。\n\nミナト電機株式会社向けの32bit マイコンについて、2027年1月分の内示数量が2,000個から4,500個へ増加しました。\n現時点の不足数量は2,900個であり、追加で3,000個の手配を検討しております。\n\nつきましては、3,000個の増産可否、分納を含む納入可能数量および納期をご確認ください。\n回答期限は2027年1月16日です。なお、納期については確認結果に基づく回答をお願いいたします。\n\nお忙しいところ恐れ入りますが、よろしくお願いいたします。\n\nネクスティエレクトロニクス株式会社\n販売企画部","params":[{"id":"email","title":"宛先","description":"送信先のメールアドレス","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"写し","description":"写し送付先のメールアドレス","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"件名","description":"メールの件名","defaultValue":"32bit マイコン3,000個の増産可否・納期確認のお願い","editable":true,"required":true}]}</oraComms>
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

Workflow time: 12018 ms (sum of node times)
Test run time: 14432 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 13378 | 1530 | 14908 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 13378 | 1530 | 14908 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 10
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 13378 | 1530 | 2 | 5 | 10 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 12018 | 11976 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 13378 |
| outputTokens | 1530 |
| inputTokenCount | 13378 |
| outputTokenCount | 1530 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-init-communications-54134bd4-569f-4bb9-962d-7b389152937a
**Job ID:** 0758b9d8-f1fb-468c-9e49-f7ba12eb7986
**Finish Reason:** stop
**Raw Event Count:** 85

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| DRAFT_COMMUNICATIONS | NODE_START, NODE_END | yes | yes |


