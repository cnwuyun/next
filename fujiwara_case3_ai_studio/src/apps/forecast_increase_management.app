{
  "name": "内示管理 Agentic アプリ",
  "internalName": "内示管理 Agentic アプリ",
  "code": "FORECAST_INCREASE_MANAGEMENT",
  "internalDescription": "顧客内示の増加を起点に、需要・受注・在庫を突き合わせて不足数量を確定し、販売計画の更新と購買申請（高額は決裁）までを一気通貫で支援する内示管理アプリ。",
  "status": "DRAFT",
  "version": 94534254,
  "specification": {
    "applicationMetadata": {
      "title": "内示管理 Agentic アプリ",
      "enableFileUpload": true,
      "initiallyHideAgentPanelIfEmpty": false,
      "pagePattern": "swimlanesPattern",
      "pageConfig": {
        "layout": "2",
        "agentContainers": [
          {
            "id": "container-shortage-alerts",
            "title": "在庫不足アラート アドバイザー",
            "agents": [
              "panelShortageAgent"
            ],
            "panelId": "PANEL_SHORTAGE_ALERTS",
            "initDisplayPromptOverride": "PANEL_SHORTAGE_ALERTS の在庫不足アラートを multiRecordWidget で表示し、決裁が必要な明細を先頭で強調してください。",
            "initDisplayWidgetListOverride": [
              "ORA_LAYOUT_MULTIRECORD"
            ]
          },
          {
            "id": "container-pending-approvals",
            "title": "購買申請決裁 アドバイザー",
            "agents": [
              "panelApprovalsAgent"
            ],
            "panelId": "PANEL_PENDING_APPROVALS",
            "initDisplayPromptOverride": "PANEL_PENDING_APPROVALS の承認待ち購買申請を multiRecordWidget で表示し、承認可否の判断に必要な金額と必要日を示してください。",
            "initDisplayWidgetListOverride": [
              "ORA_LAYOUT_MULTIRECORD"
            ]
          },
          {
            "id": "container-supplier-responses",
            "title": "サプライヤー回答 アドバイザー",
            "agents": [
              "panelSupplierAgent"
            ],
            "panelId": "PANEL_SUPPLIER_RESPONSES",
            "initDisplayPromptOverride": "PANEL_SUPPLIER_RESPONSES のサプライヤー回答状況を multiRecordWidget で表示し、回答待ちを先頭に示してください。",
            "initDisplayWidgetListOverride": [
              "ORA_LAYOUT_MULTIRECORD"
            ]
          },
          {
            "id": "container-forecast-history",
            "title": "内示＆履歴 アドバイザー",
            "agents": [
              "panelForecastAgent"
            ],
            "panelId": "PANEL_FORECAST_HISTORY",
            "initDisplayPromptOverride": "PANEL_FORECAST_HISTORY の内示と版履歴を multiRecordWidget で表示し、増加した明細を上位に示してください。",
            "initDisplayWidgetListOverride": [
              "ORA_LAYOUT_MULTIRECORD"
            ]
          },
          {
            "id": "container-sales-orders",
            "title": "販売注文 アドバイザー",
            "agents": [
              "panelSalesOrdersAgent"
            ],
            "panelId": "PANEL_SALES_ORDERS",
            "initDisplayPromptOverride": "PANEL_SALES_ORDERS の販売注文と受注残を multiRecordWidget で表示してください。",
            "initDisplayWidgetListOverride": [
              "ORA_LAYOUT_MULTIRECORD"
            ]
          },
          {
            "id": "container-inventory",
            "title": "在庫 アドバイザー",
            "agents": [
              "panelInventoryAgent"
            ],
            "panelId": "PANEL_INVENTORY",
            "initDisplayPromptOverride": "PANEL_INVENTORY の在庫・引当・有効在庫・安全在庫を multiRecordWidget で表示し、安全在庫割れを強調してください。",
            "initDisplayWidgetListOverride": [
              "ORA_LAYOUT_MULTIRECORD"
            ]
          },
          {
            "id": "container-purchase-requests",
            "title": "購買申請 アドバイザー",
            "agents": [
              "panelPurchaseAgent"
            ],
            "panelId": "PANEL_PURCHASE_REQUESTS",
            "initDisplayPromptOverride": "PANEL_PURCHASE_REQUESTS の購買申請一覧を multiRecordWidget で表示し、状態と起票元（AI/手動）を示してください。",
            "initDisplayWidgetListOverride": [
              "ORA_LAYOUT_MULTIRECORD"
            ]
          }
        ],
        "firstLane": [
          "container-shortage-alerts",
          "container-forecast-history",
          "container-sales-orders",
          "container-inventory"
        ],
        "secondLane": [
          "container-pending-approvals",
          "container-supplier-responses",
          "container-purchase-requests"
        ]
      },
      "agents": {
        "noticeControlAgent": {
          "agent": "FORECAST_INCREASE_PLAN_PR",
          "includeInSummary": true,
          "includeInActions": true,
          "includeInCommunications": true,
          "name": "内示管理アドバイザー",
          "useDraftWorkflowWhileDeveloping": true,
          "displayWidgetList": [
            "ORA_LAYOUT_MULTIRECORD"
          ]
        },
        "panelShortageAgent": {
          "agent": "FORECAST_PANEL_SHORTAGE_ALERTS",
          "includeInSummary": true,
          "includeInActions": true,
          "includeInCommunications": true,
          "name": "在庫不足アラート アドバイザー",
          "useDraftWorkflowWhileDeveloping": true,
          "displayWidgetList": [
            "ORA_LAYOUT_MULTIRECORD"
          ]
        },
        "panelApprovalsAgent": {
          "agent": "FORECAST_PANEL_PENDING_APPROVALS",
          "includeInSummary": true,
          "includeInActions": true,
          "includeInCommunications": true,
          "name": "購買申請決裁 アドバイザー",
          "useDraftWorkflowWhileDeveloping": true,
          "displayWidgetList": [
            "ORA_LAYOUT_MULTIRECORD"
          ]
        },
        "panelSupplierAgent": {
          "agent": "FORECAST_PANEL_SUPPLIER_RESPONSES",
          "includeInSummary": true,
          "includeInActions": true,
          "includeInCommunications": true,
          "name": "サプライヤー回答 アドバイザー",
          "useDraftWorkflowWhileDeveloping": true,
          "displayWidgetList": [
            "ORA_LAYOUT_MULTIRECORD"
          ]
        },
        "panelForecastAgent": {
          "agent": "FORECAST_PANEL_FORECAST_HISTORY",
          "includeInSummary": true,
          "includeInActions": true,
          "includeInCommunications": true,
          "name": "内示＆履歴 アドバイザー",
          "useDraftWorkflowWhileDeveloping": true,
          "displayWidgetList": [
            "ORA_LAYOUT_MULTIRECORD"
          ]
        },
        "panelSalesOrdersAgent": {
          "agent": "FORECAST_PANEL_SALES_ORDERS",
          "includeInSummary": true,
          "includeInActions": true,
          "includeInCommunications": true,
          "name": "販売注文 アドバイザー",
          "useDraftWorkflowWhileDeveloping": true,
          "displayWidgetList": [
            "ORA_LAYOUT_MULTIRECORD"
          ]
        },
        "panelInventoryAgent": {
          "agent": "FORECAST_PANEL_INVENTORY",
          "includeInSummary": true,
          "includeInActions": true,
          "includeInCommunications": true,
          "name": "在庫 アドバイザー",
          "useDraftWorkflowWhileDeveloping": true,
          "displayWidgetList": [
            "ORA_LAYOUT_MULTIRECORD"
          ]
        },
        "panelPurchaseAgent": {
          "agent": "FORECAST_PANEL_PURCHASE_REQUESTS",
          "includeInSummary": true,
          "includeInActions": true,
          "includeInCommunications": true,
          "name": "購買申請 アドバイザー",
          "useDraftWorkflowWhileDeveloping": true,
          "displayWidgetList": [
            "ORA_LAYOUT_MULTIRECORD"
          ]
        }
      },
      "communications": [],
      "actions": [
        {
          "id": "act_reflect_forecast",
          "code": "action1",
          "displayName": "内示を反映して販売計画を更新",
          "description": "選択した内示増を販売計画へ反映する内容を確認のうえ確定します。",
          "events": {
            "onInvoke": [
              {
                "id": "step_reflect_forecast",
                "type": "agentCommand",
                "params": {
                  "sendPayloadAsContext": true
                }
              }
            ]
          }
        },
        {
          "id": "act_create_purchase_request",
          "code": "action2",
          "displayName": "購買申請を起票",
          "description": "不足数量に対する購買申請の内容を確認のうえ起票します。高額時は決裁待ちになります。",
          "events": {
            "onInvoke": [
              {
                "id": "step_create_pr",
                "type": "agentCommand",
                "params": {
                  "sendPayloadAsContext": true
                }
              }
            ]
          }
        },
        {
          "id": "act_decide_purchase_request",
          "code": "action3",
          "displayName": "購買申請を承認・却下",
          "description": "承認待ちの購買申請を承認または却下します。",
          "events": {
            "onInvoke": [
              {
                "id": "step_decide_pr",
                "type": "agentCommand",
                "params": {
                  "sendPayloadAsContext": true
                }
              }
            ]
          }
        }
      ]
    }
  }
}
