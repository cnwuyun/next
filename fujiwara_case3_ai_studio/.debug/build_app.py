import json

APP = 'src/apps/forecast_increase_management.app'

agent = {
    "agentKey": "noticeControlAgent",
    "agentCode": "FORECAST_INCREASE_PLAN_PR",
    "config": {
        "name": "内示管理アドバイザー",
        "includeInSummary": True,
        "includeInActions": True,
        "includeInCommunications": True,
        "useDraftWorkflowWhileDeveloping": True,
        "displayWidgetList": ["ORA_LAYOUT_MULTIRECORD"]
    }
}

panels = [
    ("container-shortage-alerts", "在庫不足アラート アドバイザー", "PANEL_SHORTAGE_ALERTS",
     "PANEL_SHORTAGE_ALERTS の在庫不足アラートを multiRecordWidget で表示し、決裁が必要な明細を先頭で強調してください。", "firstLane"),
    ("container-pending-approvals", "購買申請決裁アドバイザー", "PANEL_PENDING_APPROVALS",
     "PANEL_PENDING_APPROVALS の承認待ち購買申請を multiRecordWidget で表示し、承認可否の判断に必要な金額と必要日を示してください。", "secondLane"),
    ("container-supplier-responses", "サプライヤー回答アドバイザー", "PANEL_SUPPLIER_RESPONSES",
     "PANEL_SUPPLIER_RESPONSES のサプライヤー回答状況を multiRecordWidget で表示し、回答待ちを先頭に示してください。", "secondLane"),
    ("container-forecast-history", "内示推移アドバイザー", "PANEL_FORECAST_HISTORY",
     "PANEL_FORECAST_HISTORY の内示と版履歴を multiRecordWidget で表示し、増加した明細を上位に示してください。", "firstLane"),
    ("container-sales-orders", "受注残アドバイザー", "PANEL_SALES_ORDERS",
     "PANEL_SALES_ORDERS の販売注文と受注残を multiRecordWidget で表示してください。", "firstLane"),
    ("container-inventory", "在庫状況アドバイザー", "PANEL_INVENTORY",
     "PANEL_INVENTORY の在庫・引当・有効在庫・安全在庫を multiRecordWidget で表示し、安全在庫割れを強調してください。", "firstLane"),
    ("container-purchase-requests", "購買申請状況アドバイザー", "PANEL_PURCHASE_REQUESTS",
     "PANEL_PURCHASE_REQUESTS の購買申請一覧を multiRecordWidget で表示し、状態と起票元（AI/手動）を示してください。", "secondLane"),
]

with open('.debug/patch/add_agent.json', 'w', encoding='utf-8') as f:
    json.dump(agent, f, ensure_ascii=False)

ops = [{"op": "set-layout", "layout": "2"}]
for i, (cid, title, panel_id, prompt, lane) in enumerate(panels):
    ops.append({
        "op": "upsert-container",
        "container": {
            "id": cid,
            "title": title,
            "panelId": panel_id,
            "initDisplayPromptOverride": prompt,
            "initDisplayWidgetListOverride": ["ORA_LAYOUT_MULTIRECORD"],
            "agents": ["noticeControlAgent"],
        },
        "place": {"lane": lane, "index": None},
    })

with open('.debug/patch/page_pattern.json', 'w', encoding='utf-8') as f:
    json.dump({"pagePattern": "swimlanesPattern", "ops": ops}, f, ensure_ascii=False)

print("ok")
