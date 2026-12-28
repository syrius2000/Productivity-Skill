# 計画書の LANG の版で、R/ と stan/ の全ファイルが読み込めるか。前からあるコードが壊れていないかも、ここでわかる
# 読み込むと処理が走る実行用のファイルは、後ろに並べて外す: Rscript .loop/checks/loads.R R/run_all.R
skip <- commandArgs(TRUE)
line <- grep("^LANG:", readLines(".loop/plan.md", encoding = "UTF-8", warn = FALSE), value = TRUE)[1]
bad <- 0
same <- function(name, have) {
  m <- regmatches(line, regexec(paste0("(^|[^A-Za-z])", name, " *([0-9]+[.][0-9]+)"), line))[[1]]
  ok <- length(m) == 0 || paste(strsplit(have, ".", fixed = TRUE)[[1]][1:2], collapse = ".") == m[3]
  cat(name, have, if (ok) "" else "NG 計画と違う版", "\n")
  if (!ok) bad <<- bad + 1
}
try_file <- function(f, how) {
  e <- tryCatch({ how(f); NULL }, error = conditionMessage)
  cat(if (is.null(e)) "OK" else "NG", f, e, "\n")
  if (!is.null(e)) bad <<- bad + 1
}
same("R", as.character(getRversion()))
env <- new.env()
files <- setdiff(list.files("R", "[.][rR]$", full.names = TRUE), skip)
for (f in files) try_file(f, function(f) source(f, local = env))
stan <- setdiff(list.files("stan", "[.]stan$", full.names = TRUE), skip)
if (length(stan)) same("CmdStan", cmdstanr::cmdstan_version())
for (f in stan) try_file(f, function(f) stopifnot(cmdstanr::cmdstan_model(f, compile = FALSE)$check_syntax(quiet = TRUE)))
quit(status = as.integer(bad > 0 || length(c(files, stan)) == 0))
