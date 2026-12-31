import json, glob, os

REASON = (
    '実行時入力の OraAppDisplayDiscriminator が null で、パネル固有データ（当該パネルの一覧）ではなく'
    '共通のフォールバック表示（不足アラート＋内示増）が出力された。ワークフロー側のパネル判定は実装済みだが、'
    'CLI 実行のパネルテストでは discriminator が渡らないため、パネル別表示は未検証。'
)

written = 0
for p in sorted(glob.glob('.debug/atlas/apps/forecast_increase_management/*/judge/*/judge-request.json')):
    d = json.load(open(p, encoding='utf-8'))
    rubric = d['judge']['rubric']
    result = {
        'score': 3,
        'passed': False,
        'summary': 'ウィジェット形式と数値整合性は満たすが、パネル固有の一覧が表示されず、共通のフォールバック表示となった。',
        'criterionResults': [
            {
                'criterion': rubric[0],
                'passed': False,
                'notes': 'oraInfoDisplay は multiRecordWidget で出力されたが、列構成は不足アラート用（区分／対象／内容／数量／金額／判定）であり、対象パネルの列構成ではない。' + REASON,
            },
            {
                'criterion': rubric[1],
                'passed': True,
                'notes': '表示された数値（P-003 不足280個・12,600,000円、P-001 不足2,900個・5,550,000円、内示増3件）は内蔵データと一致し、創作された行はない。',
            },
        ],
        'unsupportedClaims': [],
    }
    json.dump(result, open(os.path.join(os.path.dirname(p), 'judge-result.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)
    written += 1

print(written, 'app judge results written')
