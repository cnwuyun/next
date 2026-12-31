import json

p = '.debug/patch/init_display.inputs.json'
d = json.load(open(p, encoding='utf-8'))

old_mapping = """- PANEL_SHORTAGE_ALERTS: shortageAlerts を金額の大きい順に最大6件。列: 商品 / 不足数量 / 推奨発注数 / 発注金額 / 決裁
- PANEL_PENDING_APPROVALS: pendingApprovals を最大6件。列: 申請番号 / 商品 / 数量 / 金額 / 必要日 / 状態
- PANEL_SUPPLIER_RESPONSES: supplierResponses を最大6件。列: 回答ID / 商品 / 仕入先 / 状態 / 回答内容 / 納期
- PANEL_FORECAST_HISTORY: forecastRows を最大6件。列: 顧客 / 商品 / 前回内示 / 今回内示 / 増減 / 版
- PANEL_SALES_ORDERS: orders を最大8件。列: 注文番号 / 顧客 / 商品 / 数量 / 納期 / 状態
- PANEL_INVENTORY: inventoryRows を最大8件。列: 商品 / 倉庫 / 在庫 / 引当 / 有効在庫 / 安全在庫 / 状態
- PANEL_PURCHASE_REQUESTS: purchaseRequests を最大8件。列: 申請番号 / 商品 / 数量 / 金額 / 状態 / 起票元
discriminator が上記以外または空の場合は、shortageAlerts と forecastIncreases の要点を表示してください。"""

new_mapping = """以下のいずれかに該当した場合、そのパネルのデータだけを使います（大文字小文字は区別しない）。
1. discriminator に「SHORTAGE」または「gealerts」を含む → shortageAlerts を金額の大きい順に最大6件。列: 商品 / 不足数量 / 推奨発注数 / 発注金額 / 決裁
2. discriminator に「APPROVAL」または「pprovals」を含む → pendingApprovals を最大6件。列: 申請番号 / 商品 / 数量 / 金額 / 必要日 / 状態
3. discriminator に「SUPPLIER」または「esponses」を含む → supplierResponses を最大6件。列: 回答ID / 商品 / 仕入先 / 状態 / 回答内容 / 納期
4. discriminator に「HISTORY」「FORECAST」または「thistory」を含む → forecastRows を最大6件。列: 顧客 / 商品 / 前回内示 / 今回内示 / 増減 / 版
5. discriminator に「INVENTORY」または「nventory」を含む → inventoryRows を最大8件。列: 商品 / 倉庫 / 在庫 / 引当 / 有効在庫 / 安全在庫 / 状態
6. discriminator に「PURCHASE」または「requests」を含む → purchaseRequests を最大8件。列: 申請番号 / 商品 / 数量 / 金額 / 状態 / 起票元
7. discriminator に「SALES」「ORDER」または「esorders」を含む → orders を最大8件。列: 注文番号 / 顧客 / 商品 / 数量 / 納期 / 状態
上記1〜7の判定は番号順に評価し、最初に該当したものだけを使います。どれにも該当しない、または discriminator が空の場合は、shortageAlerts と forecastIncreases の要点を表示してください。"""

assert old_mapping in d['prompt'], 'mapping block not found'
d['prompt'] = d['prompt'].replace(old_mapping, new_mapping)

json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
print('prompt updated')
