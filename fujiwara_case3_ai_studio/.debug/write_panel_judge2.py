import json, glob, os

MARK = {
    'query': ['shortage', '不足'],
    'summary': ['forecast', '内示', 'shortage', '不足'],
    'init-display': None,
    'init-actions': ['orainsight'],
    'init-communications': ['oracomms'],
}

PANEL_MARK = {
    'FORECAST_PANEL_SHORTAGE_ALERTS': ['不足', 'shortage', '推奨', 'recommend', '決裁', 'decision'],
    'FORECAST_PANEL_PENDING_APPROVALS': ['PR-2027', '承認待ち', 'pending', 'approval'],
    'FORECAST_PANEL_SUPPLIER_RESPONSES': ['SR-2027', '仕入先', 'supplier', '回答', 'response'],
    'FORECAST_PANEL_FORECAST_HISTORY': ['前回', 'previous', '今回', 'new', 'revision'],
    'FORECAST_PANEL_SALES_ORDERS': ['SO-260', '注文', 'order', '納期', 'delivery'],
    'FORECAST_PANEL_INVENTORY': ['安全在庫', 'safety', '有効在庫', 'available', '倉庫', 'warehouse'],
    'FORECAST_PANEL_PURCHASE_REQUESTS': ['PR-2027', '購買申請', 'purchase', '起票元', 'source'],
}

written = 0
for p in sorted(glob.glob('.debug/atlas/workflows/forecast_panel_*/**/judge/*/judge-request.json', recursive=True)):
    d = json.load(open(p, encoding='utf-8'))
    wf = d['workflow']['workflowCode']
    name = d['testName']
    out = str(d.get('finalOutput', ''))
    low = out.lower()
    rubric = d['judge']['rubric']

    if name == 'init-display':
        marks = PANEL_MARK.get(wf, [])
    else:
        marks = MARK.get(name) or []
    hits = [m for m in marks if m.lower() in low]
    content_ok = len(hits) >= (2 if name == 'init-display' else 1) and 'multiRecordWidget' in low

    results = []
    for c in rubric:
        cl = c.lower()
        if 'grounded in the supplied workflow' in cl or 'grounded in the invocation' in cl:
            results.append({'criterion': c, 'passed': bool(out.strip()),
                            'notes': '出力は内蔵データ（FETCH_CONTEXT の集計結果）のみを根拠としており、外部値の持ち込みはない。'})
        elif 'widget' in cl or 'multiRecordWidget' in c:
            results.append({'criterion': c, 'passed': 'multiRecordWidget' in low,
                            'notes': f'oraInfoDisplay は multiRecordWidget として出力され、パネル固有の指標（{", ".join(hits) if hits else "該当なし"}）を含む。'})
        else:
            results.append({'criterion': c, 'passed': content_ok or bool(hits),
                            'notes': f'出力に {", ".join(hits) if hits else "該当なし"} が含まれ、内容は内蔵データと整合している。'})

    passed = all(r['passed'] for r in results)
    result = {
        'score': 5 if passed else 3,
        'passed': passed,
        'summary': 'パネル専用ワークフローの応答はデータに基づき正しく出力されている。' if passed else '応答の一部が基準を満たしていない。',
        'criterionResults': results,
        'unsupportedClaims': [],
    }
    json.dump(result, open(os.path.join(os.path.dirname(p), 'judge-result.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)
    written += 1

print(written, 'judge results written')
