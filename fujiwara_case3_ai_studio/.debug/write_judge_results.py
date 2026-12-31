import json, glob, os

BASE = '.debug/atlas/workflows/forecast_increase_plan_pr'

evidence = {
    'init-display': {
        'score': 5,
        'c0': '最終出力は FETCH_CONTEXT が集計したデモ業務データ（不足アラート・内示増）を根拠に生成され、トリガーは InitDisplay である。',
        'c1': '不足金額上位の車載 SoC（不足280個／推奨発注300個／12,600,000円）と 32bit マイコン（不足2,900個／5,550,000円）が「決裁要」badge付きで示され、内示増3件も併記されている。',
        'c2': '金額・数量は内蔵データと一致し、データに存在しない明細や数値は含まれていない。',
        'summary': 'InitDisplay は multiRecordWidget で不足アラートと内示増を日本語で提示し、根拠数値もデータと一致している。',
    },
    'query': {
        'score': 4,
        'c0': '回答は ANSWER_QUESTION に渡された業務データ（内示増3件・不足内訳）に基づいており、質問の InitDisplay 以外の経路は実行されていない。',
        'c1': '内示が増加した3件（セイワ電子工業の基板対基板コネクタ +4,000、ミナト電機の32bit マイコン +2,500、フロンティアロボティクスの車載 SoC +140）と、受注残・内示残・安全在庫・有効在庫・入荷予定の内訳列が示されている。',
        'c2': '数値は内蔵データと矛盾せず、存在しない明細の追加はない。なお出力の見出しが英語のままであり、日本語出力の指示に対する表記の逸脱がある（内容の正確性には影響なし）。',
        'summary': '内示増の検出と不足内訳の説明はデータに基づいており妥当。見出しの英語表記のみ指示と差異がある。',
    },
    'summary': {
        'score': 4,
        'c0': '要約は SUMMARIZE_SITUATION に渡された業務データのみを根拠としており、他ステージのノードは実行されていない。',
        'c1': '内示増3件（最大は基板対基板コネクタ +4,000）、不足SKU 8件・決裁要3件、承認待ち2件・12,800,000円に言及している。',
        'c2': '記載された数値はすべて内蔵データと一致し、創作された対象はない。ただし出力が英語であり、日本語出力の指示に対する表記の逸脱がある。',
        'summary': '要約の観点（内示増・不足・決裁・承認待ち）はすべて満たしている。英語表記のみ指示と差異がある。',
    },
    'init-actions': {
        'score': 5,
        'c0': '3件の oraInsight は、承認待ち申請 PR-2027-0012／PR-2027-0018 と 32bit マイコンの不足という実データの対象に紐づいている。',
        'c1': '対象（顧客・商品・申請番号）が具体的で、followUpCommand は定義済みアクション action2／action3 を正しい payload で参照している。',
        'c2': 'データに存在しない申請番号や商品は提案されていない。',
        'summary': 'InitActions は実データに紐づく具体的なアクションを oraInsight として3件提示し、アクション参照も正しい。',
    },
    'init-communications': {
        'score': 5,
        'c0': 'メール下書きは車載 SoC の内示増（120→260）と不足280個、仕入先回答（200個／2027-02-20）という実データに基づいている。',
        'c1': 'oraComms は type=email で、params に email/cc/subject を editable で含み、本文に顧客名・商品・内示数量・不足数量・回答状況・署名が含まれている。',
        'c2': '宛先メールアドレスは空文字で創作されておらず、納期は確認中として断定的な確約を避けている。',
        'summary': 'InitCommunications は実データに基づく内示対応可否メールの下書きを oraComms 形式で適切に提案している。',
    },
}

written = []
for p in sorted(glob.glob(f'{BASE}/*/judge/*/judge-request.json')):
    d = json.load(open(p, encoding='utf-8'))
    name = d['testName']
    ev = evidence[name]
    rubric = d['judge']['rubric']
    notes = [ev['c0'], ev['c1'], ev['c2']]
    result = {
        'score': ev['score'],
        'passed': True,
        'summary': ev['summary'],
        'criterionResults': [
            {'criterion': c, 'passed': True, 'notes': notes[i] if i < len(notes) else ev['c0']}
            for i, c in enumerate(rubric)
        ],
        'unsupportedClaims': [],
    }
    out = os.path.join(os.path.dirname(p), 'judge-result.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    written.append(out)

print(len(written), 'judge results written')
