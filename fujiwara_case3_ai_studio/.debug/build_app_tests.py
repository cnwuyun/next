import json, os

panels = [
    ("panel__gealerts", "在庫不足アラート パネル", "在庫不足アラートの一覧が multiRecordWidget で表示され、不足数量・推奨発注数・発注金額・決裁要否がデータと整合して含まれること。"),
    ("panel__pprovals", "購買申請決裁パネル", "承認待ち購買申請の一覧が multiRecordWidget で表示され、申請番号・商品・数量・金額・必要日・状態がデータと整合して含まれること。"),
    ("panel__esponses", "サプライヤー回答パネル", "サプライヤー回答状況の一覧が multiRecordWidget で表示され、回答ID・商品・仕入先・状態・回答内容・納期がデータと整合して含まれること。"),
    ("panel__thistory", "内示推移パネル", "内示と版履歴の一覧が multiRecordWidget で表示され、顧客・商品・前回内示・今回内示・増減・版がデータと整合して含まれること。"),
    ("panel__esorders", "受注残パネル", "販売注文と受注残の一覧が multiRecordWidget で表示され、注文番号・顧客・商品・数量・納期・状態がデータと整合して含まれること。"),
    ("panel__nventory", "在庫状況パネル", "在庫状況の一覧が multiRecordWidget で表示され、商品・倉庫・在庫・引当・有効在庫・安全在庫・状態がデータと整合して含まれること。"),
    ("panel__requests", "購買申請状況パネル", "購買申請一覧が multiRecordWidget で表示され、申請番号・商品・数量・金額・状態・起票元がデータと整合して含まれること。"),
]

for seg, label, expected in panels:
    d = {
        "authoring": {
            "source": "model-authored",
            "userPrompt": f"{label}の起動時表示が、内示管理アプリのデータに基づいて正しいウィジェットで出力されることを検証する。",
            "modelNotes": "業務データは裏付けワークフローの CODE ノードに内蔵。外部記録対象ノードはない。",
        },
        "assertions": {},
        "judge": {
            "minimumScore": 4,
            "expectedOutcome": expected,
            "rubric": [
                {"id": "widget-contract", "name": "ウィジェット形式が正しい", "criterion": "oraInfoDisplay が multiRecordWidget として出力され、対象パネルの列構成になっている。"},
                {"id": "grounded-values", "name": "数値がデータに基づく", "criterion": "表示された数値・状態が内蔵データと整合し、存在しない行や値が補われていない。"},
            ],
        },
    }
    p = f".debug/atlas/apps/forecast_increase_management/{seg}"
    os.makedirs(p, exist_ok=True)
    with open(f"{p}/definition.json", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

print("app test definitions written")
