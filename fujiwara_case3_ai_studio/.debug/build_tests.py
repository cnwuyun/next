import json

WF = 'src/workflows/forecast_increase_plan_pr.wf'
base = '.debug/atlas/workflows/forecast_increase_plan_pr'

common_authoring = {
    "source": "model-authored",
    "userPrompt": "内示増に基づく販売計画の更新と発注申請を支援する Agentic App 用ワークフローのアプリステージ応答を検証する。",
    "modelNotes": "業務データは CODE ノード内蔵のデモデータ。外部記録対象ノードはないため testData.nodes は空。"
}

def build(name, hint, message, must_exec, must_not, expected, rubric):
    return {
        "authoring": common_authoring,
        "input": {
            "message": message,
            "triggerType": "app",
            "parameters": {"appHint": hint, "OraUserContext": "", "OraAppContext": ""}
        },
        "defaults": {"dataSource": "file", "evaluationMode": "hybrid"},
        "assertions": {},
        "pathAssertions": {"mustExecute": must_exec, "mustNotExecute": must_not},
        "judge": {"minimumScore": 4, "expectedOutcome": expected, "rubric": rubric},
        "testData": {
            "status": "ready",
            "capturePolicy": "model-generated",
            "generationPrompt": "アプリステージのルーティングと応答形式のみを検証するため、外部データの記録は不要。",
            "nodes": {}
        }
    }

defs = {}

defs["init-display"] = build(
    "init-display", "InitDisplay",
    "アプリ起動時の内示管理パネルを表示して。",
    ["FETCH_CONTEXT", "BUILD_STARTUP_VIEW"],
    ["ANSWER_QUESTION", "SUMMARIZE_SITUATION", "SUGGEST_ACTIONS", "DRAFT_COMMUNICATIONS"],
    "内示増・不足・承認待ちのいずれかを multiRecordWidget 形式の一覧として提示し、数値が内蔵デモデータと一致していること。",
    [
        {"id": "widget-output", "name": "一覧ウィジェットが出力される", "criterion": "oraInfoDisplay が1つ出力され、patternId が multiRecordWidget である。"},
        {"id": "grounded-values", "name": "数値がデータに基づく", "criterion": "不足数量や金額などの数値が内蔵デモデータと整合し、推測値が含まれていない。"}
    ]
)

defs["query"] = build(
    "query", "Query",
    "内示が増えた商品と、その不足数量の内訳を教えて。",
    ["FETCH_CONTEXT", "ANSWER_QUESTION"],
    ["BUILD_STARTUP_VIEW", "SUMMARIZE_SITUATION", "SUGGEST_ACTIONS", "DRAFT_COMMUNICATIONS"],
    "内示が増加した明細（セイワ電子工業の基板対基板コネクタ、ミナト電機の32bitマイコン、フロンティアロボティクスの車載SoC）を示し、不足数量を受注残・内示残・安全在庫・有効在庫・入荷予定の内訳で説明すること。",
    [
        {"id": "increase-detection", "name": "内示増を正しく指摘", "criterion": "内示が増加した3件の顧客・商品と増加数量に言及している。"},
        {"id": "shortage-breakdown", "name": "不足内訳を示す", "criterion": "不足数量の計算内訳（受注残・内示残・安全在庫・有効在庫・入荷予定）を示している。"}
    ]
)

defs["summary"] = build(
    "summary", "Summary",
    "内示対応の状況を要約して。",
    ["FETCH_CONTEXT", "SUMMARIZE_SITUATION"],
    ["BUILD_STARTUP_VIEW", "ANSWER_QUESTION", "SUGGEST_ACTIONS", "DRAFT_COMMUNICATIONS"],
    "内示増の件数、不足SKU数と決裁必要件数、承認待ち購買申請の件数と金額を含む2〜3文の要約を返すこと。",
    [
        {"id": "summary-scope", "name": "要約の観点を満たす", "criterion": "内示増件数・不足SKU数・決裁必要件数・承認待ち件数と金額に言及している。"},
        {"id": "no-fabrication", "name": "推測値がない", "criterion": "データに存在しない数値や対象を作り出していない。"}
    ]
)

defs["init-actions"] = build(
    "init-actions", "InitActions",
    "次に取るべきアクションを提案して。",
    ["FETCH_CONTEXT", "SUGGEST_ACTIONS"],
    ["BUILD_STARTUP_VIEW", "ANSWER_QUESTION", "SUMMARIZE_SITUATION", "DRAFT_COMMUNICATIONS"],
    "内示反映・購買申請起票・承認判断のいずれかに関わる具体的なアクションを oraInsight として最大3件提案し、対象の顧客・商品または申請番号を含むこと。",
    [
        {"id": "action-shape", "name": "アクション形式が正しい", "criterion": "oraInsight 要素として title と shortDescription が出力されている。"},
        {"id": "concrete-target", "name": "対象が具体的", "criterion": "提案に対象の顧客・商品または申請番号が含まれている。"}
    ]
)

defs["init-communications"] = build(
    "init-communications", "InitCommunications",
    "内示対応可否の連絡メールの下書きを作って。",
    ["FETCH_CONTEXT", "DRAFT_COMMUNICATIONS"],
    ["BUILD_STARTUP_VIEW", "ANSWER_QUESTION", "SUMMARIZE_SITUATION", "SUGGEST_ACTIONS"],
    "顧客または仕入先への内示対応可否連絡メールを oraComms（type=email）で提案し、params に email/cc/subject を含み、本文に対象の顧客・商品・内示数量が含まれること。",
    [
        {"id": "comms-shape", "name": "oraComms 形式", "criterion": "oraComms 要素が出力され、type が email、params に email/cc/subject が含まれる。"},
        {"id": "content-grounded", "name": "内容がデータに基づく", "criterion": "本文に対象の顧客名・商品・内示数量または不足数量が反映されている。"}
    ]
)

import os
for name, d in defs.items():
    p = f'{base}/{name}'
    os.makedirs(p, exist_ok=True)
    with open(f'{p}/definition.json', 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

print("definitions written:", list(defs))
