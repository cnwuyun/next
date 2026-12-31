import json

link = {
    "code": "FORECAST_INCREASE_MANAGEMENT",
    "appCode": "FORECAST_INCREASE_MANAGEMENT",
    "name": "内示管理 Agentic アプリ",
    "useDraftApplicationWhileDeveloping": True,
}

skill = {
    "skillId": "forecast_notice_registration",
    "name": "内示の登録と販売計画への反映",
    "description": "顧客から届いた内示（需要予測の改訂）を登録し、販売計画への反映、不足数量の確認、購買申請の要否を案内する。",
    "prompt": (
        "顧客から新しい内示（暫定的な需要予測の改訂）を受け取ったときに使うスキルです。\n\n"
        "手順:\n"
        "1. 顧客名、商品（型番・商品名）、対象月（YYYY-MM）、今回の内示数量、受領日、変更理由を復唱して確認する。"
        "不足している項目があれば、推測せずユーザーに確認する。\n"
        "2. 内示管理 Agentic アプリのデータで、対象の顧客・商品・対象月の最新版内示と販売計画数量を照合し、"
        "前回版との増減（第N版）を明示する。\n"
        "3. 登録後の影響として、不足数量（受注残 + 内示残 + 安全在庫 − (有効在庫 + 入荷予定)）、"
        "推奨発注数量、発注金額、承認閾値 3,000,000 円に対する決裁要否を示す。\n"
        "4. 登録・反映はユーザーの明確な指示があった場合のみ実行し、実行内容を提示して確認を取る。"
        "実行結果には登録内容（顧客・商品・対象月・版・数量）と販売計画の更新後数量を示す。\n"
        "5. 高額（3,000,000 円以上）の場合は「承認待ち」となり決裁が必要であることを明記する。\n\n"
        "注意:\n"
        "- 数値は必ずアプリのデータに基づき、推測や創作をしない。\n"
        "- この環境はデモデータで動作しており Fusion へは未接続のため、実登録は行われない旨を結果に明記する。\n"
        "- 回答は日本語で簡潔にまとめ、最後に「次のアクション」を1〜3行示す。"
    ),
}

with open('.debug/patch/plugin_link.json', 'w', encoding='utf-8') as f:
    json.dump(link, f, ensure_ascii=False)
with open('.debug/patch/plugin_skill.json', 'w', encoding='utf-8') as f:
    json.dump(skill, f, ensure_ascii=False)
print("ok")
