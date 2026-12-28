# 公開後の主な変更の記録 (2026-09-06 〜 2026-12-28)

created: 2026-12-28 (JST)
author: Claude

## 対象期間

2026-09-06 〜 2026-12-28 (JST)

これより前の経緯は、[archive_summary_001](./archive_summary_001_0904.md) から [archive_summary_004](./archive_summary_004_0906.md) にあります。

## この文書の役割

開発が一区切りついたので、Gitのコミット履歴を見なくても流れがわかるように、大きな変化だけをコミットの内容から書き出しました。日付はコミットの日付です。改行コードの設定やREADMEの小さな直しは省いています。

## 主な変更

| 日付 | 変更 | 対象 |
| --- | --- | --- |
| 2026-09-06 | Skill集の最初の公開版（v2.3） | 全体 |
| 2026-09-13 | Quality Loopの案件準備を、AIが手伝う `prepare-case` として追加。次の担当と依頼文を示す `next_step` の案内も追加 | `quality-review`、`quality-response` |
| 2026-09-14 | コード理解の手順を見直し、`SKILL.md` を短く整理 | `code-understanding-pro` |
| 2026-09-19 | 読みやすい応答のSkillを追加 | `i-have-adhd` |
| 2026-10-25 | 手元で使っていた短い版に置き換え | `grilling` |
| 2026-11-11 | 批判的検討のSkillを追加。依頼内容からSkillを選ぶ表と、選ばれ方の小さな評価も追加 | `falsify-me`、`README.md`、`evals/` |
| 2026-12-01 〜 12-07 | 時期で変わる主張は、確かめてから判定するように変更。その後、元のリポジトリの版に同期し、分野別の参考資料を拡充。READMEは作業の流れの順に並べ替え | `falsify-me`、`README.md` |
| 2026-12-28 | 計画と評価をClaude、実装をAntigravity CLIが受け持つ開発ループを追加（v4.0.1）。収録は15 Skillsに | `agy-loop` |
| 2026-12-28 | 実情と合わない利用条件の記載を消し、全Skillのライセンスを MIT に統一 | `code-understanding-pro`、`README.md` |

## 残っていること

- `grilling` を短い版に置き換えたあと、古い版を前提にしたテスト `test_grilling_limits_frontier_to_important_decisions` が失敗したままです。
- `code-understanding-pro` の説明文が「Use when」で始まらないため、`test_all_skill_frontmatter_has_valid_discovery_fields` が失敗したままです。
- `evals/portfolio-routing-results.md` の測定は14 Skillsのときのものです。`agy-loop` を加えた15 Skillsでは、まだ測っていません。
