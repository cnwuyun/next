import json, os

WFS = [
    ('forecast_panel_shortage_alerts', 'FORECAST_PANEL_SHORTAGE_ALERTS', '在庫不足アラート'),
    ('forecast_panel_pending_approvals', 'FORECAST_PANEL_PENDING_APPROVALS', '購買申請承認待ち'),
    ('forecast_panel_supplier_responses', 'FORECAST_PANEL_SUPPLIER_RESPONSES', 'サプライヤー回答'),
    ('forecast_panel_forecast_history', 'FORECAST_PANEL_FORECAST_HISTORY', '内示＆履歴'),
    ('forecast_panel_sales_orders', 'FORECAST_PANEL_SALES_ORDERS', '販売注文'),
    ('forecast_panel_inventory', 'FORECAST_PANEL_INVENTORY', '在庫'),
    ('forecast_panel_purchase_requests', 'FORECAST_PANEL_PURCHASE_REQUESTS', '購買申請'),
]

COMMON = {
    'authoring': {
        'source': 'model-authored',
        'userPrompt': '内示管理 Agentic アプリのパネル専用ワークフローのアプリステージ応答を検証する。',
        'modelNotes': '業務データは CODE ノード内蔵のデモデータ。外部記録対象ノードはない。',
    },
    'defaults': {'dataSource': 'file', 'evaluationMode': 'hybrid'},
    'assertions': {},
    'testData': {
        'status': 'ready',
        'capturePolicy': 'model-generated',
        'generationPrompt': 'アプリステージのルーティングと応答形式のみを検証するため、外部データの記録は不要。',
        'nodes': {},
    },
}

def stage(name, hint, message, must_exec, must_not, expected, rubric):
    d = {
        'authoring': COMMON['authoring'],
        'input': {'message': message, 'triggerType': 'app', 'parameters': {'appHint': hint, 'OraUserContext': '', 'OraAppContext': ''}},
        'defaults': COMMON['defaults'],
        'assertions': {},
        'pathAssertions': {'mustExecute': must_exec, 'mustNotExecute': must_not},
        'judge': {'minimumScore': 4, 'expectedOutcome': expected, 'rubric': rubric},
        'testData': COMMON['testData'],
    }
    return d

for slug, code, title in WFS:
    d = f'.debug/atlas/workflows/{slug}'
    defs = {
        'init-display': stage(
            'init-display', 'InitDisplay', '',
            ['FETCH_CONTEXT', 'BUILD_STARTUP_VIEW'],
            ['ANSWER_QUESTION', 'SUMMARIZE_SITUATION', 'SUGGEST_ACTIONS', 'DRAFT_COMMUNICATIONS'],
            f'{title} パネル専用の一覧が multiRecordWidget で表示され、対象データの列と行が内蔵データと整合していること。',
            [
                {'id': 'panel-dataset', 'name': 'パネル固有データが表示される', 'criterion': f'表示内容が「{title}」のデータセットであり、他パネルのデータを主表示にしていない。'},
                {'id': 'grounded-values', 'name': '数値がデータに基づく', 'criterion': '表示された数値が内蔵データと整合し、存在しない行や値が補われていない。'},
            ],
        ),
        'query': stage(
            'query', 'Query', '不足数量の内訳を教えて。',
            ['FETCH_CONTEXT', 'ANSWER_QUESTION'],
            ['BUILD_STARTUP_VIEW', 'SUMMARIZE_SITUATION', 'SUGGEST_ACTIONS', 'DRAFT_COMMUNICATIONS'],
            '不足数量を「受注残 + 内示残 + 安全在庫 − (有効在庫 + 入荷予定)」の内訳で、データに基づいて説明すること。',
            [
                {'id': 'shortage-breakdown', 'name': '不足内訳を示す', 'criterion': '不足数量の計算内訳または対象商品の不足数量を示している。'},
                {'id': 'no-fabrication', 'name': '推測値がない', 'criterion': 'データに存在しない数値や対象を作り出していない。'},
            ],
        ),
        'summary': stage(
            'summary', 'Summary', '状況を要約して。',
            ['FETCH_CONTEXT', 'SUMMARIZE_SITUATION'],
            ['BUILD_STARTUP_VIEW', 'ANSWER_QUESTION', 'SUGGEST_ACTIONS', 'DRAFT_COMMUNICATIONS'],
            '内示増・不足・承認待ちの状況を2〜3文で要約し、データの数値を含むこと。',
            [
                {'id': 'summary-scope', 'name': '要約の観点を満たす', 'criterion': '内示増・不足・承認待ちのいずれかに数値付きで言及している。'},
                {'id': 'no-fabrication', 'name': '推測値がない', 'criterion': 'データに存在しない数値や対象を作り出していない。'},
            ],
        ),
        'init-actions': stage(
            'init-actions', 'InitActions', '',
            ['FETCH_CONTEXT', 'SUGGEST_ACTIONS'],
            ['BUILD_STARTUP_VIEW', 'ANSWER_QUESTION', 'SUMMARIZE_SITUATION', 'DRAFT_COMMUNICATIONS'],
            '実データに紐づくアクションを oraInsight として最大3件提案し、対象を含むこと。',
            [
                {'id': 'action-shape', 'name': 'アクション形式が正しい', 'criterion': 'oraInsight 要素として title と shortDescription が出力されている。'},
                {'id': 'concrete-target', 'name': '対象が具体的', 'criterion': '商品コードまたは申請番号などの具体的な対象が含まれている。'},
            ],
        ),
        'init-communications': stage(
            'init-communications', 'InitCommunications', '',
            ['FETCH_CONTEXT', 'DRAFT_COMMUNICATIONS'],
            ['BUILD_STARTUP_VIEW', 'ANSWER_QUESTION', 'SUMMARIZE_SITUATION', 'SUGGEST_ACTIONS'],
            '内示対応可否連絡のメール下書きを oraComms（type=email）で提案し、params に email/cc/subject を含むこと。',
            [
                {'id': 'comms-shape', 'name': 'oraComms 形式', 'criterion': 'oraComms が type=email で、params に email/cc/subject を含む。'},
                {'id': 'content-grounded', 'name': '内容がデータに基づく', 'criterion': '対象の商品や内示数量・不足数量が本文に反映されている。'},
            ],
        ),
    }
    for name, obj in defs.items():
        p = f'{d}/{name}'
        os.makedirs(p, exist_ok=True)
        with open(f'{p}/definition.json', 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)

print('definitions written for', len(WFS), 'workflows')
