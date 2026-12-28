# 計画: 何を、誰が何のために
TEST: Rscript -e 'testthat::test_dir("tests/testthat", stop_on_failure = TRUE)'
LANG: R 4.3
PATHS: R/, tests/testthat/

作るもの: 関数の名前、入力、出力、使ってよいパッケージ
作らないもの: 今回はやらないこと
テストは新しいファイルに足す。乱数を使う関数は seed を引数で受け取る。

AC-1: 手計算か別の実装の値との差が 1e-8 以下
CHECK: Rscript .loop/checks/known.R
AC-2: n=5、1000回の模擬で、95%区間の被覆率が 0.95 ± モンテカルロ誤差の3倍（0.929〜0.971）
CHECK: Rscript .loop/checks/coverage.R
AC-3: 決めた版で、前からあるコードもすべて読み込める
CHECK: Rscript .loop/checks/loads.R
=== checks/known.R
source("R/my_ci.R")
got <- my_ci(c(1, 2, 3, 4)); print(got)
stopifnot(abs(got - c(0.4457, 4.5543)) < 1e-4)
=== checks/coverage.R
source("R/my_ci.R"); set.seed(20260101); n_sim <- 1000
hit <- replicate(n_sim, { ci <- my_ci(rnorm(5, 1)); ci[1] <= 1 && 1 <= ci[2] })
print(mean(hit)); stopifnot(abs(mean(hit) - 0.95) <= 3 * sqrt(0.95 * 0.05 / n_sim))
=== hidden
Rscript .eval/other.R
=== hidden/other.R
（別のseed、別のデータ、別の実装との比較など）
-----
任意の行: MODEL（1回目のモデル）、MINUTES（テストの上限）、EDIT（変えてよい既存のテスト）、
          LOCAL（.gitignore で無視しているがテストに要るもの。合成データだけ）
PATHS、EDIT、LOCAL は、カンマで区切る。checks/loads.R は用意済みなので書かなくてよい。
標本を大きくすると、t の代わりに z を使う間違いを見逃す。
