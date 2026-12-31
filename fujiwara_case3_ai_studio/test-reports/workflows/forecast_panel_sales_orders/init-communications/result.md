# Workflow Test Result: init-communications

**Status:** PASSED
**Workflow:** FORECAST_PANEL_SALES_ORDERS (DRAFT v94539222)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitCommunications trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 9156 ms (sum of node times)
**Test Run Time:** 11347 ms
**Test File:** `test/workflows/forecast_panel_sales_orders/init-communications.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_sales_orders\init-communications\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_sales_orders\init-communications\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_sales_orders\init-communications\result.html`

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
<oraComms>{"title":"ミナト電機株式会社への内示増対応可否連絡","shortDescription":"32bit マイコンの内示増に関する対応可否を、仕入先確認中として顧客へ連絡するメール草案です。","actionText":"メール草案を作成","type":"email","content":"ミナト電機株式会社\n調達部 三浦様\n\nいつもお世話になっております。\nネクスティエレクトロニクス株式会社 販売企画部です。\n\n2027年1月分の「32bit マイコン」につきまして、内示数量が2,000個から4,500個へ増加した件を確認いたしました。\n現在、商品全体で2,900個の不足が見込まれており、仕入先へ3,000個の増産可否および納期を確認しております。\n\n仕入先からの回答期限は2027年1月16日となっており、現時点では対応可否および納期を確約できる状況ではございません。回答を確認次第、対応可能数量と納期の見込みをご連絡いたします。\n\nご不便をおかけしますが、何卒ご了承くださいますようお願いいたします。\n\nネクスティエレクトロニクス株式会社\n販売企画部","params":[{"id":"email","title":"宛先メールアドレス","description":"送信先のメールアドレス","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"写し先メールアドレス","description":"写しを送信するメールアドレス。複数の場合はカンマ区切り","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"件名","description":"メールの件名","defaultValue":"32bit マイコン内示増分の対応可否について","editable":true,"required":true}]}</oraComms>
<oraComms>{"title":"アジアンセミコンダクターへの増産・納期確認依頼","shortDescription":"32bit マイコン3,000個の増産可否と納期について、仕入先へ確認するメール草案です。","actionText":"メール草案を作成","type":"email","content":"アジアンセミコンダクター\nご担当者様\n\nいつもお世話になっております。\nネクスティエレクトロニクス株式会社 販売企画部です。\n\nミナト電機株式会社向け「32bit マイコン（P-001）」について、2027年1月分の内示数量が4,500個へ増加したため、追加で3,000個の増産可否をご確認ください。\n\n現在、商品全体で2,900個の不足が見込まれております。つきましては、以下について2027年1月16日までにご回答をお願いいたします。\n・追加3,000個の対応可能数量\n・対応可能な場合の納期または分納予定\n・全量対応が難しい場合の最短納入可能数量と納期\n\n現時点では顧客への納期を確約しておりません。対応可能数量および納期をご確認のうえ、ご回答くださいますようお願いいたします。\n\nネクスティエレクトロニクス株式会社\n販売企画部","params":[{"id":"email","title":"宛先メールアドレス","description":"送信先のメールアドレス","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"写し先メールアドレス","description":"写しを送信するメールアドレス。複数の場合はカンマ区切り","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"件名","description":"メールの件名","defaultValue":"32bit マイコン3,000個の増産可否および納期確認のお願い","editable":true,"required":true}]}</oraComms>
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

Workflow time: 9156 ms (sum of node times)
Test run time: 11347 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 13378 | 1718 | 15096 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 13378 | 1718 | 15096 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 10
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 13378 | 1718 | 2 | 5 | 10 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 9156 | 9115 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 13378 |
| outputTokens | 1718 |
| inputTokenCount | 13378 |
| outputTokenCount | 1718 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-init-communications-29a1ca64-7f7f-42db-8dda-f2f1269163b8
**Job ID:** eefc7550-512e-4bca-b2fe-4e6364b577b3
**Finish Reason:** stop
**Raw Event Count:** 100

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| DRAFT_COMMUNICATIONS | NODE_START, NODE_END | yes | yes |


