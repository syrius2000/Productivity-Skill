# 計画: 何を推定するか
TEST: Rscript -e 'testthat::test_dir("tests/testthat", stop_on_failure = TRUE)'
LANG: R 4.3, CmdStan 2.36
PATHS: stan/, R/, tests/testthat/
MINUTES: 60

モデル: 尤度、事前分布とその理由、パラメータの名前
作るもの: stan/ のファイル、fit_model(data, seed)（CmdStanMCMC を返す）、make_data(truth, seed)
発散が出たとき、adapt_delta を上げるだけで済ませない。

AC-1: 発散0、木の深さの上限0、R-hat 1.01未満、ESS（bulkとtail）400以上
CHECK: Rscript .loop/checks/diag.R
AC-2: 真の値を事前分布から引いた100組で、90%区間に入る割合が 0.90 ± モンテカルロ誤差の3倍（0.81〜0.99）
CHECK: Rscript .loop/checks/recovery.R
AC-3: 決めた版で、R/ と stan/ のすべてを読み込める
CHECK: Rscript .loop/checks/loads.R
=== checks/diag.R
for (f in list.files("R", full.names = TRUE)) source(f)
fit <- fit_model(make_data(c(mu = 0, sigma = 1), 1), 1); x <- fit$draws(); stopifnot(all(is.finite(x)))
s <- posterior::summarise_draws(x, "sd", "rhat", "ess_bulk", "ess_tail"); print(s$variable[s$sd == 0]); s <- s[s$sd > 0, ]
d <- fit$diagnostic_summary(quiet = TRUE); print(s)
stopifnot(nrow(s) > 0, sum(d$num_divergent, d$num_max_treedepth) == 0, max(s$rhat) < 1.01, min(s$ess_bulk, s$ess_tail) >= 400)
=== checks/recovery.R
for (f in list.files("R", full.names = TRUE)) source(f)
prior <- function() c(mu = rnorm(1), sigma = abs(rnorm(1))) # モデルの事前分布と同じにする
hit <- sapply(1:100, function(i) { set.seed(i); th <- prior(); fit <- fit_model(make_data(th, i), i)
  q <- sapply(names(th), function(p) quantile(fit$draws(p), c(.05, .95))); q[1, ] <= th & th <= q[2, ] })
print(rowMeans(hit)); stopifnot(abs(rowMeans(hit) - 0.9) <= 3 * sqrt(0.9 * 0.1 / 100))
=== hidden
Rscript .eval/other.R
=== hidden/other.R
（共役で解ける特別な場合との一致など）
-----
任意の行: MODEL（1回目のモデル）、EDIT（変えてよい既存のテスト）、LOCAL（無視しているが要る合成データ）
PATHS、EDIT、LOCAL は、カンマで区切る。checks/loads.R は用意済みなので書かなくてよい。
真の値を1つに固定すると、正しいモデルでも90%にならない。必ず事前分布から引く。
