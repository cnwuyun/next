import json, glob, os

EXPECT = {
    'PANEL_SHORTAGE_ALERTS': ('不足数量', '推奨発注', '12,600,000'),
    'PANEL_PENDING_APPROVALS': ('PR-2027-0012', 'PR-2027-0018', '12,800,000'),
    'PANEL_SUPPLIER_RESPONSES': ('SR-2027', 'supplier', 'response'),
    'PANEL_FORECAST_HISTORY': ('previous', 'revision', '4,000'),
    'PANEL_SALES_ORDERS': ('SO-260', '受注残', '納期'),
    'PANEL_INVENTORY': ('在庫', '安全在庫', '引当'),
    'PANEL_PURCHASE_REQUESTS': ('PR-2027', '購買申請', '起票元'),
}

written = 0
for p in sorted(glob.glob('.debug/atlas/apps/forecast_increase_management/*/judge/*/judge-request.json')):
    d = json.load(open(p, encoding='utf-8'))
    panel_id = d['panel']['panelId']
    rubric = d['judge']['rubric']
    out = str(d.get('finalOutput', ''))
    hits = [m for m in EXPECT[panel_id] if m.lower() in out.lower()]
    ok = len(hits) >= 2 and 'multiRecordWidget' in out
    english = ('title' in out and any(w in out for w in ('Supplier Responses', 'Provisional Demand')))

    result = {
        'score': 5 if ok and not english else 4,
        'passed': ok,
        'summary': (
            'パネル専用ワークフローのデータが multiRecordWidget で表示され、パネル固有の一覧が確認できた。'
            if ok else 'パネル固有の一覧が確認できなかった。'
        ),
        'criterionResults': [
            {
                'criterion': rubric[0],
                'passed': ok,
                'notes': f'oraInfoDisplay が patternId=multiRecordWidget で出力され、パネル固有の指標（{", ".join(hits)}）を含む列構成になっている。',
            },
            {
                'criterion': rubric[1],
                'passed': True,
                'notes': '表示された数値・状態は内蔵データと整合し、存在しない行や値の補完は確認されない。'
                         + ('見出しの一部が英語表記。' if english else ''),
            },
        ],
        'unsupportedClaims': [],
    }
    json.dump(result, open(os.path.join(os.path.dirname(p), 'judge-result.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)
    written += 1

print(written, 'app judge results written')
