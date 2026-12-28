# 計画: 何を、誰が何のために
TEST: python3 -m pytest -q
LANG: Python 3.9
PATHS: src/, tests/

作るもの: 関数の名前、入力、出力、使ってよいパッケージ
作らないもの: 今回はやらないこと
テストは新しいファイルに足す。

AC-1: 手計算か別の実装の値との差が 1e-9 以下
CHECK: python3 .loop/checks/known.py
AC-2: 空、文字列、欠測だけの入力は ValueError か TypeError
CHECK: python3 .loop/checks/bad_input.py
AC-3: 決めた版で、前からあるコードもすべて読み込める
CHECK: python3 .loop/checks/loads.py
=== checks/known.py
import sys; sys.path.insert(0, "src")
from my_module import my_function
got = my_function([1, 2, 3, 4]); print(got)
sys.exit(abs(got - 2.5) > 1e-9)
=== checks/bad_input.py
（同じように、期待と違えば0以外で終わらせる）
=== hidden
python3 .eval/other.py
=== hidden/other.py
（別のseed、別のデータ、別の実装との比較など）
-----
任意の行: MODEL（1回目のモデル）、MINUTES（テストの上限）、EDIT（変えてよい既存のテスト）、
          LOCAL（.gitignore で無視しているがテストに要るもの。合成データだけ）
PATHS、EDIT、LOCAL は、カンマで区切る。checks/loads.py は用意済みなので書かなくてよい。
パッケージを足すなら TEST と CHECK を .venv/bin/python にする。
