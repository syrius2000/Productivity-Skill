# agy-loop 導入手順

計画と評価はClaude、実装はAntigravity CLI（agy）、計画の確定とマージは人。小さな開発を、合格基準を先に決めて進めるための道具です。

> **患者データ、個人情報、社外秘は対象外です。** リポジトリにあるなら始めないでください。
> 「学習に使わない」設定は、会社や共同研究先の許可の代わりになりません。本物のデータは、リポジトリのフォルダの外に置いてください。見張りはファイル名を見るだけで、見落としがあります。

## 1. 入れる

要るもの: Mac、git、`/usr/bin/python3`（Command Line Tools に入っています）、Claude Code、Antigravity CLI（`agy login` まで）。Claude Code と agy には、別に契約が要ります。

このSkillのフォルダの中で実行します。

```bash
bash scripts/install.sh
```

見るだけなら `--dry-run` を付けます。コマンドは `~/.local/bin/agy-loop`、ひな形と設定は `~/.local/share/agy-loop/`、記録は `~/.local/state/agy-loop/` に入ります。ホームの直下には何も作らず、agyとClaude Codeの普段の設定も変えません。

## 2. 始める

使うリポジトリのフォルダで打ちます。

```bash
~/.local/bin/agy-loop hands
```

初めてのリポジトリでは、誰のものか、AIに渡してよいか、誰が引き継ぐかを聞かれます。答えは `AI-USE.md` に残ります。「はい」と答えるまで、agyは動きません。

そのあとに出るURLをブラウザか携帯で開き、「待機」と送ります。端末の画面には文字を打てません。閉じずに置いておきます。

あとはClaude Duetで「agy-loopで、〇〇を作って」と頼みます。人がするのは、計画の「確定」、送信カードの許可、マージの判断です。

DuetがMacのセッションを読むには、そのチャットを信頼済みデバイス限定にする必要があります。**一度限定にすると、元に戻せません。**

はじめての方は、先に `~/.local/bin/agy-loop practice` で練習用のリポジトリを作れます。

## 3. 知っておくこと

- **使い方:** `agy-loop --help` と `agy-loop 操作 --help`。
- **止まるとき:** データや鍵らしいファイルがあるとき、AIに渡す許可の記録がないとき、同じ理由で2回続けて落ちたとき、往復3回で合格しないとき。
- **agyにできること:** 作業コピーの中だけで、確認なしに編集とコマンドを実行します。push、sudo、ssh、鍵の読み取りは禁止です。
- **守りの限界:** テストは、agyが書いたコードをMacで動かします。決まった鍵の置き場所は読めず、決めた場所の外には書けませんが、通信は止めず、ホームのほかのファイルは読めます。環境変数の鍵は、`TOKEN` や `API_KEY` などの名前で見分けて外すだけです。大事な鍵やファイルのあるMacでは、差分を読む前に動くことを承知のうえで使ってください。
- **手足のセッション:** agy-loop の操作は許可を聞かずに進みます。会社の設定などで自動の許可が使えないときは `agy-loop hands --mode dontAsk`。
- **許可を足す:** `~/.local/share/agy-loop/allow.local.txt` に1行ずつ（例 `read_url(repo.example.org)`、Stanのコンパイルなら `write_file(~/.cmdstan)`）。
- **設定:** `~/.local/share/agy-loop/config` に `名前=値` で書きます。名前は `agy-loop status` に出ます。
- **成績:** `~/.local/state/agy-loop/history.csv`。実装1回が1行で、Rの `read.csv()` で読めます。
- **外す:** `~/.local/bin/agy-loop uninstall`。記録も消すなら `--purge`。
