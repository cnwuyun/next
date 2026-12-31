import json, os

panels = [
    ("panel__gealerts", "在庫不足アラート パネル",
     "不足数量・推奨発注数・発注金額・決裁要否を 在庫不足アラート データで表示している。"),
    ("panel__pprovals", "購買申請承認待ち パネル",
     "承認待ち購買申請の申請番号・商品・数量・金額・必要日・状態を表示している。"),
    ("panel__esponses", "サプライヤー回答 パネル",
     "サプライヤー回答の回答ID・商品・仕入先・状態・回答内容・納期を表示している。"),
    ("panel__thistory", "内示＆履歴 パネル",
     "内示と版履歴を顧客・商品・前回内示・今回内示・増減・版で表示している。"),
    ("panel__esorders", "販売注文 パネル",
     "販売注文の注文番号・顧客・商品・数量・納期・状態を表示している。"),
    ("panel__nventory", "在庫 パネル",
     "在庫の商品・倉庫・在庫・引当・有効在庫・安全在庫・状態を表示している。"),
    ("panel__requests", "購買申請 パネル",
     "購買申請の申請番号・商品・数量・金額・状態・起票元を表示している。"),
]

for seg, label, expected in panels:
    d = {
        "authoring": {
            "source": "model-authored",
            "userPrompt": f"{label}の起動時表示が、パネル専用ワークフローのデータに基づいて正しいウィジェットで出力されることを検証する。",
            "modelNotes": "業務データはパネル専用ワークフローの CODE ノードに内蔵。外部記録対象ノードはない。",
        },
        "assertions": {},
        "judge": {
            "minimumScore": 4,
            "expectedOutcome": expected,
            "rubric": [
                {"id": "widget-contract", "name": "ウィジェット形式が正しい",
                 "criterion": "oraInfoDisplay が multiRecordWidget として出力され、対象パネルの列構成になっている。"},
                {"id": "grounded-values", "name": "数値がデータに基づく",
                 "criterion": "表示された数値・状態が内蔵データと整合し、存在しない行や値が補われていない。"},
            ],
        },
    }
    p = f".debug/atlas/apps/forecast_increase_management/{seg}"
    os.makedirs(p, exist_ok=True)
    with open(f"{p}/definition.json", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

print("definitions written:", len(panels))
