# falsify-me

主張・会話、プロジェクトの初期案、コードを批判的に検討し、根拠のある最小の改善へつなぐスキルです。反対意見を増やすこと自体を目的にせず、結論や意思決定を変え得る論点に絞ります。

## 使いどころ

- 「この主張を批判的に検討して改善して」
- 「この計画の破綻条件と、先に行う最小の実験を示して」
- 「このコードの契約違反を調べ、最小の修正案を示して」

通常の説明、校正、デバッグ、一般的なレビューやブレインストーミングでは、明示的に批判・反証・ストレステストを求められた場合を除き起動対象にしません。詳細な用途選択、判定基準、安全境界は [SKILL.md](./SKILL.md) を参照してください。

## 検討の進め方

会話・主張には `references/discourse.md`、プロジェクト案には `references/project.md`、コードには `references/code.md` を使います。重大なリスク、医薬品品質、受容判断などでは `references/risk-management.md` も参照します。判定は各重要主張について `SURVIVES`、`REVISE`、`FAILS`、`INCONCLUSIVE` を使い、主張の判定、改善案の検証状態、リスク受容を混同しません。

## 正本と評価状態

このスキル（`falsify-me`）の開発正本は [falsify-me開発リポジトリ](https://github.com/syrius2000/falsify-me)（`skills/falsify-me/`）であり、このディレクトリは汎用スキルポートフォリオ向けの集約・配布パッケージ同期先です。

開発側では 2026-11-10 アーカイブ時点で独立 QA が HOLD であり、OpenSpec タスク 4.2・4.3 も未完了のままでした。その後、**2026-12-07 に以下を上流で反映し、本ディレクトリへ同期しました（上流正本コミット `240237f`）**。

- 2026-12-01 の先行改訂（`Observed` のセッション内限定、学習由来知識の `Hypothesis` 扱い、時期依存主張の確認ルール）を上流開発リポジトリへ統合。
- 全リファレンス（`discourse.md`, `project.md`, `code.md`, `risk-management.md`）を英語化し、ICH Q9(R1)（§3, §4.1–4.6, §5.1–5.3）の評価基準・3 ブロックチェックリスト・3 層分離出力骨格で補強。
- **改訂後の評価状態**: 2026-12-07 改訂後の **C01–C21 全件再評価・OpenSpec Change 再起票・独立 QA は未実施**です。隔離環境で代表 4 ケース（`C01`, `C08`, `C10`, `C15`）のスポット再実行と Claude Code による読み取り点検のみ実施済みです。

従来の 11 月時点の記録は [評価サマリー](https://github.com/syrius2000/falsify-me/blob/main/evaluation/results/summary.md)、[選択測定](https://github.com/syrius2000/falsify-me/blob/main/evaluation/results/selection-exploratory-20261110.md)、[引き継ぎ](https://github.com/syrius2000/falsify-me/blob/main/HANDOFF-2026-11-06.md) を、Microsoft 365 Copilot 向けの日本語単一ファイル版は [ja/copilot-instructions.md](https://github.com/syrius2000/falsify-me/blob/main/ja/copilot-instructions.md) を参照してください。

この記録は評価上の限界を利用者に伝えるもので、個別の用途で有用性や安全性を保証しません。重要な判断では一次資料、専門家、適用される手順と権限を確認してください。

