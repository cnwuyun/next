# Token Usage Log

| 日付 | プロジェクト | 内容 | 備考 |
|---|---|---|---|
| 2026-12-30 | fujiwara_case4_ai_studio | Fusion実データ連携の受注・購買申請自動生成ワークフロー構築（AI Studio BOノード・プロンプト・ライブ検証）と ATLAS テスト 3 件（primary-path / check-ready-false-path / check-shortage-false-path） | 使用量の詳細取得は不可。セッション単位で記録 |
| 2026-12-31 | fujiwara_case4_ai_studio | テストデータ整備（model-compacted 再構成）およびファイルデータテスト 3 件実行・合格 | AI units: 15（3 token units、3/3 cases computed） |
| 2026-12-31 | fujiwara_case4_ai_studio | 新規ワークフロー PR_DELIVERY_CONFIRMATION（購買申請 納期確認エージェント）構築・ライブ検証、および ATLAS テスト 3 件（primary-path / check-pr-found-false-path / check-supplier-false-path）実行・合格 | AI units: 15（3 token units、3/3 cases computed） |
| 2026-12-31 | fujiwara_case4_ai_studio | PR_DELIVERY_CONFIRMATION に仕入先納期回答（回答済み納期）の報告分岐を追加し、テスト 5 件（primary-path 更新、check-supplier-reply-false-path / check-supplier-true-path 追加）実行・合格 | AI units: 25（5 token units、5/5 cases computed） |
| 2026-12-31 | fujiwara_case4_ai_studio | PR 381718 の仕入先設定（F-I-T Motion Company）・NoteToBuyer への仕入先納期回答記録・配分作成・提出、PR_DELIVERY_CONFIRMATION の NoteToBuyer 直読み改修とテスト 5 件実行・合格、ライブ検証 | テストスイート: AI units 25（5 token units、5/5 cases computed）。Fusion REST 操作は別途実行 |
