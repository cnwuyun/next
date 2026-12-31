import json, os

agents = [
    ('panelShortageAgent', 'FORECAST_PANEL_SHORTAGE_ALERTS', '在庫不足アラート アドバイザー', 'PANEL_SHORTAGE_ALERTS', 'container-shortage-alerts'),
    ('panelApprovalsAgent', 'FORECAST_PANEL_PENDING_APPROVALS', '購買申請決裁 アドバイザー', 'PANEL_PENDING_APPROVALS', 'container-pending-approvals'),
    ('panelSupplierAgent', 'FORECAST_PANEL_SUPPLIER_RESPONSES', 'サプライヤー回答 アドバイザー', 'PANEL_SUPPLIER_RESPONSES', 'container-supplier-responses'),
    ('panelForecastAgent', 'FORECAST_PANEL_FORECAST_HISTORY', '内示＆履歴 アドバイザー', 'PANEL_FORECAST_HISTORY', 'container-forecast-history'),
    ('panelSalesOrdersAgent', 'FORECAST_PANEL_SALES_ORDERS', '販売注文 アドバイザー', 'PANEL_SALES_ORDERS', 'container-sales-orders'),
    ('panelInventoryAgent', 'FORECAST_PANEL_INVENTORY', '在庫 アドバイザー', 'PANEL_INVENTORY', 'container-inventory'),
    ('panelPurchaseAgent', 'FORECAST_PANEL_PURCHASE_REQUESTS', '購買申請 アドバイザー', 'PANEL_PURCHASE_REQUESTS', 'container-purchase-requests'),
]

os.makedirs('.debug/patch/panel_agents', exist_ok=True)
for key, code, name, panel_id, container_id in agents:
    args = {
        'agentKey': key,
        'agentCode': code,
        'config': {
            'name': name,
            'includeInSummary': True,
            'includeInActions': True,
            'includeInCommunications': True,
            'useDraftWorkflowWhileDeveloping': True,
            'displayWidgetList': ['ORA_LAYOUT_MULTIRECORD'],
        },
    }
    with open(f'.debug/patch/panel_agents/{key}.json', 'w', encoding='utf-8') as f:
        json.dump(args, f, ensure_ascii=False)

ops = []
for key, code, name, panel_id, container_id in agents:
    ops.append({
        'op': 'upsert-container',
        'container': {
            'id': container_id,
            'title': name,
            'panelId': panel_id,
            'agents': [key],
        },
    })

with open('.debug/patch/page_pattern_agent_remap.json', 'w', encoding='utf-8') as f:
    json.dump({'pagePattern': 'swimlanesPattern', 'ops': ops}, f, ensure_ascii=False)

print('agent patches written:', len(agents))
