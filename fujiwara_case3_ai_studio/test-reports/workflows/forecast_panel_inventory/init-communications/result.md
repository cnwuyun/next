# Workflow Test Result: init-communications

**Status:** PASSED
**Workflow:** FORECAST_PANEL_INVENTORY (DRAFT v94539191)
**Scenario:** sync-plan app-stage
**Test Intent:** Verify the workflow routes the Agentic App InitCommunications trigger context through its dedicated app-stage path and returns the expected app-stage output.
**Data Source:** file
**Evaluation:** hybrid
**Workflow Time:** 13393 ms (sum of node times)
**Test Run Time:** 14786 ms
**Test File:** `test/workflows/forecast_panel_inventory/init-communications.json`
**JSON Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_inventory\init-communications\result.json`
**Markdown Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_inventory\init-communications\result.md`
**HTML Report:** `C:\EEE\code\08_work\Fusion-Setup-Configuration-Registry\project\fujiwara_case3_ai_studio\test-reports\workflows\forecast_panel_inventory\init-communications\result.html`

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
{"title":"内示増分への対応可否ご連絡（フロンティアロボティクス株式会社）","shortDescription":"車載 SoC の内示増に対する供給可否を顧客へ連絡するメール案です。","actionText":"メール案を確認","type":"email","content":"フロンティアロボティクス株式会社\n調達部 一ノ瀬様\n\nいつもお世話になっております。\nネクスティエレクトロニクス株式会社 販売企画部です。\n\n車載 SoC (ADAS) につきまして、2027年1月の内示数量が120個から260個へ増加しております。\n現時点の不足数量は280個です。\n\n仕入先へ増産および納期を確認しており、一部対応可能との回答を受けておりますが、現時点では全量の納期を確約できる状況ではございません。確認結果を踏まえ、供給可否および納期を改めてご連絡いたします。\n\n回答期限：未設定（仕入先確認後、速やかに回答いたします）\n\nご不便をおかけしますが、何卒ご理解賜りますようお願い申し上げます。\n\nネクスティエレクトロニクス株式会社\n販売企画部","params":[{"id":"email","title":"宛先","description":"送信先のメールアドレス","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"写し","description":"写しの送付先メールアドレス","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"件名","description":"メールの件名","defaultValue":"車載 SoC (ADAS) 内示増分への対応可否について","editable":true,"required":true}]}
</oraComms>
<oraComms>
{"title":"32bit マイコンの増産・納期確認依頼","shortDescription":"ミナト電機株式会社向け内示増に伴う増産可否と納期を仕入先へ確認するメール案です。","actionText":"メール案を確認","type":"email","content":"アジアンセミコンダクター ご担当者様\n\nいつもお世話になっております。\nネクスティエレクトロニクス株式会社 販売企画部です。\n\nミナト電機株式会社向けの32bit マイコンについて、2027年1月の内示数量が2,000個から4,500個へ増加しております。\n現在の不足数量は2,900個であり、内示増分への対応として3,000個の増産を希望しております。\n\nつきましては、3,000個の増産可否、分納を含む納入可能数量および納期をご確認ください。現時点では納期を確約せず、供給可否を確認中です。\n\n回答期限：2027年1月16日\n\nお手数をおかけしますが、期限までにご回答くださいますようお願いいたします。\n\nネクスティエレクトロニクス株式会社\n販売企画部","params":[{"id":"email","title":"宛先","description":"送信先のメールアドレス","defaultValue":"","editable":true,"required":true},{"id":"cc","title":"写し","description":"写しの送付先メールアドレス","defaultValue":"","editable":true,"required":false},{"id":"subject","title":"件名","description":"メールの件名","defaultValue":"32bit マイコンの増産可否および納期確認のお願い","editable":true,"required":true}]}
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

Workflow time: 13393 ms (sum of node times)
Test run time: 14786 ms (includes CLI overhead)
Diagnostic token telemetry: observed from runtime events; diagnostic only and not the authority for AI Unit charges

Diagnostic Token Aggregate

| Input Tokens | Output Tokens | Total Tokens | Model |
| --- | --- | --- | --- |
| 13378 | 1622 | 15000 | oci-agent/openai.gpt-5.6-luna |

| Node | Input Tokens | Output Tokens | Total Tokens | Model | Source |
| --- | --- | --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 13378 | 1622 | 15000 | oci-agent/openai.gpt-5.6-luna | computed:inputTokens+outputTokens, nodeProgressMessage.nodeStepInfo.details[0].inputTokens, nodeProgressMessage.nodeStepInfo.details[0].modelName, nodeProgressMessage.nodeStepInfo.details[0].outputTokens |


AI Units: computed
Total AI Units: 10
Measurement source: runtime-calculated

| Model | Model Type | Action Type | Invocations | Input Tokens | Output Tokens | Calculated Units | Base Multiplier | Charged AI Units | Rate Card |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| oci-agent/openai.gpt-5.6-luna | PREMIUM | GENERAL | 1 | 13378 | 1622 | 2 | 5 | 10 | 2026-10-16 |

| Node | Node Time (ms) | LLM Call Time (ms) | Details |
| --- | --- | --- | --- |
| DRAFT_COMMUNICATIONS | 13393 | 13333 | 1 runtime detail; see JSON report |

| Observed Field | Values |
| --- | --- |
| modelName | "oci-agent/openai.gpt-5.6-luna" |
| inputTokens | 13378 |
| outputTokens | 1622 |
| inputTokenCount | 13378 |
| outputTokenCount | 1622 |

## Test Data

Capture policy: model-generated

| Node | Node Type | Capture Mode | Truncated | Items | Response Bytes |
| --- | --- | --- | --- | --- | --- |

## Workflow Run

**Conversation ID:** workflow-test-init-communications-4f0addd5-0133-444f-9ddb-0fe2e84d20a9
**Job ID:** 4df71943-80b3-4cdb-80e1-bb23680769d2
**Finish Reason:** stop
**Raw Event Count:** 93

| Node | Events | Input Captured | Output Captured |
| --- | --- | --- | --- |
| START | NODE_EXECUTED | yes | yes |
| FETCH_CONTEXT | NODE_EXECUTED | yes | yes |
| ROUTE_STAGE | NODE_START, NODE_END | yes | yes |
| DRAFT_COMMUNICATIONS | NODE_START, NODE_END | yes | yes |


