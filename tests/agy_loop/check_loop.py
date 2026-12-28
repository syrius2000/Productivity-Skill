"""agy-loop の通しの試験。代役の agy を使い、一時フォルダの中だけで動く。

使い方: python3 -m pytest -q tests/agy_loop/check_loop.py   （pytest-xdist があれば -n 8）
PY39=本物のPython 3.9 があれば、道具そのものと「古い版で壊れる実装」の試験に使う。
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
KIT = Path(os.environ.get("KIT", HERE.parent.parent / ".agents/skills/agy-loop"))
PY39 = os.environ.get("PY39") or shutil.which("python3.9") or ""
NOW = "%d.%d" % sys.version_info[:2]
PLAN = """# 計画: 足し算
TEST: python3 -m pytest -q
LANG: 今の版
PATHS: src/, tests/

AC-1: 2+2 が 4
CHECK: python3 -c 'import sys; sys.path.insert(0, "src"); import calc; assert calc.add(2, 2) == 4'
AC-2: 7+1 が 8
CHECK: python3 .loop/checks/two.py
=== checks/two.py
import sys; sys.path.insert(0, "src"); import calc; print(calc.add(7, 1)); sys.exit(calc.add(7, 1) != 8)
=== hidden
python3 .eval/h.py
=== hidden/h.py
import sys; sys.path.insert(0, "src"); import calc; print("SECRET", calc.add(40, 2)); assert calc.add(40, 2) == 42
"""


class Box:
    def __init__(self, tmp):
        self.t = tmp
        self.home, self.fake, self.repo = tmp / "ho me", tmp / "fake", tmp / "my repo"  # 空白入りの場所で試す
        for d in (self.home, self.fake, tmp / "bin", self.repo):
            d.mkdir()
        shutil.copy(HERE / "agy", tmp / "bin/agy")
        (tmp / "bin/agy").chmod(0o755)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CLAUDE", "BASH_", "XDG"))}
        self.env.update(HOME=str(self.home), FAKE=str(self.fake), PATH="%s:%s" % (tmp / "bin", os.environ["PATH"]), GITHUB_TOKEN="ghp_x", BASH_DEFAULT_TIMEOUT_MS="60000")
        self.sh("git config --global user.name t; git config --global user.email t@example.com; git config --global init.defaultBranch main")
        if PY39:
            (tmp / "bin/python3.9").write_text('#!/bin/bash\nexec "%s" "$@"\n' % PY39)
            (tmp / "bin/python3.9").chmod(0o755)
        assert self.sh('bash "%s/scripts/install.sh"' % KIT)[0] == 0, self.out
        self.state, self.share = self.home / ".local/state/agy-loop", self.home / ".local/share/agy-loop"

    def sh(self, cmd, cwd=None, stdin=None, env=None):
        r = subprocess.run(["bash", "-c", cmd], cwd=cwd or self.repo, env=dict(self.env, **(env or {})), text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, **({"input": stdin} if stdin is not None else {"stdin": subprocess.DEVNULL}), timeout=100)
        self.out = r.stdout
        return r.returncode, r.stdout

    def al(self, *a, stdin=None, cwd=None, env=None, code=0):
        prog = [PY39, "-I"] if PY39 else []
        r = subprocess.run([*prog, str(self.home / ".local/bin/agy-loop"), *a], cwd=cwd or self.repo, env=dict(self.env, **(env or {})), text=True,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **({"input": stdin} if stdin is not None else {"stdin": subprocess.DEVNULL}), timeout=100)
        self.out = r.stdout
        assert code is None or r.returncode == code, "%s rc=%d\n%s" % (a, r.returncode, r.stdout)
        return r.stdout

    def tty(self, cmd, keys, cwd=None):
        """端末のふりをして打つ"""
        import pty
        import select
        pid, fd = pty.fork()
        if pid == 0:
            os.chdir(cwd or self.repo)
            os.execvpe("bash", ["bash", "-c", cmd], self.env)
        got, t0 = b"", time.time()
        while time.time() - t0 < 60:
            if select.select([fd], [], [], 0.2)[0]:
                try:
                    x = os.read(fd, 9999)
                except OSError:
                    break
                if not x:
                    break
                got += x
            elif keys and re.search(rb"(> |\[y/N\] )$", got):
                os.write(fd, (keys.pop(0) + "\n").encode())
                got += b"\n"
        self.out = got.decode("utf-8", "replace").replace("\r", "")
        return os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), self.out

    def old_repo(self):
        (self.repo / "src").mkdir()
        (self.repo / "tests").mkdir()
        (self.repo / "src/old.py").write_text("def one(): return 1\n")
        (self.repo / "tests/test_old.py").write_text("import sys; sys.path.insert(0, 'src')\nfrom old import one\ndef test_one(): assert one() == 1\n")
        self.sh("git init -q; git add -A; git commit -qm init")
        self.pledge()
        return self

    def pledge(self, ok="yes"):
        self.al("init", "--owner", "試験", "--ai-ok", ok, "--basis", "作り物", "--successor", "担当")

    def play(self, *s):
        (self.fake / "scenario").write_text("\n".join(s) + "\n")

    def calls(self):
        p = self.fake / "calls.jsonl"
        return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []

    def commit(self):
        return re.search(r"COMMIT: ([0-9a-f]{40})", self.out)[1]

    def go(self, *s, name="t1", plan=PLAN, code=0):
        self.play(*s)
        return self.al("go", name, stdin=plan, code=code)

    def rec(self, name="t1"):
        return next((self.state / "records").glob("*/%s*" % name))


@pytest.fixture
def b(tmp_path):
    return Box(tmp_path).old_repo()


# ---------- 普段の流れ ----------
def test_full_cycle(b):
    main = b.sh("git rev-parse HEAD")[1]
    o = b.go("bad", "good")
    assert "関門: NG" in o and "AC-1" in o and "テスト: tests/test_calc.py::test_add" in o and "次: Claudeが評価します" in o
    assert "return a - b" in o  # 短い差分は要約に入る
    c1 = b.commit()
    b.al("done", "t1", stdin="COMMIT: %s\n" % c1, code=1)
    assert "関門が通っていない" in b.out
    o = b.al("fix", "t1", stdin="COMMIT: %s\n- [高] src/calc.py:2 引き算になっている\n" % c1)
    c2 = b.commit()
    assert "関門: OK" in o and c1 != c2 and "2回目" in o
    calls = b.calls()
    assert [c["args"][1] for c in calls] == ["gemini-helium-high", "gemini-pro-orchestrator-neon"]
    assert "引き算" in calls[1]["review"] and calls[0]["review"] == ""
    assert b.sh("git rev-parse HEAD")[1] == main and b.sh("git status --porcelain")[1] == ""
    o = b.al("done", "t1", stdin="COMMIT: %s\n- [低] 説明が短い\n" % c2)
    assert "マージは人の作業" in o and b.sh("git rev-parse HEAD")[1] == main
    doc = b.sh("git show work/t1:docs/agy-loop/t1.md")[1]
    assert "説明が短い" in doc and "2+2 が 4" in doc and not re.search("SECRET|hidden|検査", doc)
    assert not list((b.state / "work").glob("*/t1"))
    o = b.al("done", "t1", "--merge")  # あとからマージを頼まれたとき
    assert "main に入れました" in o and (b.repo / "src/calc.py").exists() and "work/t1" not in b.sh("git branch")[1]
    rows = list(csv.DictReader(open(b.state / "history.csv")))
    assert [(r["round"], r["verdict"], r["machine"], r["high"], r["low"]) for r in rows] == [("1", "FAIL", "NG", "1", "0"), ("2", "PASS", "OK", "0", "1")]
    assert "作業中のものはありません" in b.al("status")


def test_done_merge_in_one(b):
    b.go("good")
    o = b.al("done", "t1", "--merge", stdin="COMMIT: %s\n" % b.commit())
    assert "main に入れました" in o and "合わせたテストも通過" in o
    assert b.sh("git status --porcelain")[1] == "" and "docs/agy-loop/t1.md" in b.sh("git ls-files")[1]


def test_merge_never_breaks_main(b):
    b.go("good")
    c = b.commit()
    (b.repo / "src/calc.py").write_text("x = 1\n")
    b.sh("git add -A; git commit -qm clash")
    head = b.sh("git rev-parse HEAD")[1]
    b.al("done", "t1", "--merge", stdin="COMMIT: %s\n" % c, code=1)
    assert "合わさりません" in b.out and b.sh("git rev-parse HEAD")[1] == head and b.sh("git status --porcelain")[1] == ""
    b.sh("git rm -q src/calc.py; echo 'def test_z(): assert 0' > tests/test_z.py; git add -A; git commit -qm z")
    b.al("done", "t1", "--merge", code=1)
    assert "テストが落ちます" in b.out
    b.sh("git rm -q tests/test_z.py; git commit -qm z2; echo x >> src/old.py")
    b.al("done", "t1", "--merge", code=1)
    assert "コミットしていない変更" in b.out
    b.sh("git checkout -q src/old.py")
    b.al("done", "t1", "--merge")


def test_retype_and_wait(b):
    b.play("slow")
    o = b.al("go", "t1", stdin=PLAN, env={"BASH_DEFAULT_TIMEOUT_MS": "21000"})
    assert "まだ実行中です" in o and "もう一度打つと" in o
    assert "実装役" in b.al("status")
    o = b.al("go", "t1", stdin=PLAN)  # 同じコマンドの打ち直し
    assert "STATE: DONE" in o and len(b.calls()) == 1
    assert "STATE: DONE" in b.al("go", "t1", stdin=PLAN) and "STATE: DONE" in b.al("go", "t1") and len(b.calls()) == 1
    b.al("go", "t1", stdin=PLAN.replace("足し算", "引き算"), code=1)
    assert "もう始まっています" in b.out
    review = "COMMIT: %s\n- [中] x\n" % re.search("[0-9a-f]{40}", b.al("go", "t1"))[0]
    b.play("bad", "good")
    b.al("fix", "t1", stdin=review)
    assert "2回目" in b.al("fix", "t1", stdin=review) and len(b.calls()) == 2  # 打ち直しで3回目を始めない


def test_split_plan_and_checksum(b):
    a, z = PLAN[:300], PLAN[300:]
    b.play("good")
    assert "続きを送って" in b.al("go", "t1", "--more", stdin=a)
    s = subprocess.run(["cksum"], input=z, text=True, stdout=subprocess.PIPE).stdout.split()[0]
    b.al("go", "t1", "--sum", "1", stdin=z, code=1)
    assert "送った文と違います" in b.out and not b.calls()
    assert "関門: OK" in b.al("go", "t1", "--sum", s, stdin=z)
    assert "STATE: DONE" in b.al("go", "t1", stdin=z)
    b.al("go", "t2", "--more", stdin=a)
    assert "送りかけ" in b.al("stop", "t2")


# ---------- わざと壊した実装 ----------
@pytest.mark.parametrize("s,word", [
    ("outside", "範囲外の変更: README.md"), ("pledge", "範囲外の変更: AI-USE.md"), ("deltest", "元からあるテストの削除"), ("weaken", "元からあるテストの変更"),
    ("skip", "テストを飛ばす指定"), ("conftest", "テストの動き方を変える"), ("breakold", "テスト: tests/test_old.py::test_one"), ("link", "リンクか、入れ子"),
    ("nested", "リンクか、入れ子"), ("ac2", "AC-2"), ("hid", "検査"), ("ignored", "テスト")])
def test_broken_work_is_caught(b, s, word):
    b.sh("echo '*.csv' > .gitignore; git add -A; git commit -qm ig")
    o = b.go(s)
    assert "関門: NG" in o and word in o, o
    if s == "ignored":
        assert "コミットに入っていないファイル" in o and "src/out.csv" in o
    c = b.commit()
    b.al("done", "t1", stdin="COMMIT: %s\n" % c, code=1)
    if s == "ignored":  # 実装役が作った無視ファイルがデータらしくても、次の回は止まらない
        b.play("good")
        assert "関門: OK" in b.al("fix", "t1", stdin="COMMIT: %s\n- [中] ファイルに頼らない\n" % c)


@pytest.mark.parametrize("s,state,word", [("none", "NOCHANGE", "変更がありません"), ("denied", "NOCHANGE", "BLOCKED: Rscript"), ("fail", "ERROR", "quota exceeded"),
                                          ("status", "ERROR", "失敗しました"), ("switch", "STOP", "ブランチが切り替わった"), ("hook", "STOP", "フックが変わりました")])
def test_stopped_rounds_do_not_count(b, s, state, word):
    o = b.go(s, "good", code=1)
    assert "STATE: " + state in o and word in o
    if s == "hook":
        os.unlink(b.repo / ".git/hooks/pre-commit")
    o = b.al("go", "t1", stdin=PLAN)
    assert "1回目" in o and "関門: OK" in o
    if s == "status":
        assert "残っていた変更を控えて" in o


def test_tampering_is_undone(b):
    o = b.go("loop")
    assert ".loop を変えたので、元に戻しました" in o and "関門: OK" in o
    b.play("commit")
    o = b.al("go", "t2", stdin=PLAN)
    assert "取り込み直しました" in o and "関門: OK" in o
    b.play("push")
    b.sh("git init -q --bare ../r.git; git remote add origin ../r.git; git push -q origin main")
    b.al("go", "t3", stdin=PLAN)
    assert (b.fake / "push").read_text() != "0" and b.sh("git ls-remote origin")[1].count("refs/heads") == 1


def test_agy_never_sees_the_hidden_check(b):
    b.go("bad", "good")
    b.al("fix", "t1", stdin="COMMIT: %s\n- [中] x\n" % b.commit())
    for c in b.calls():
        assert not any("hidden" in p or "h.py" in p for p in c["loop"]) and "SECRET" not in json.dumps(c, ensure_ascii=False)
        p = c["conf"]["permissions"]
        rec = str((b.state / "records").resolve())
        assert "read_file(%s)" % rec in p["deny"] and "command(git push)" in p["deny"] and "read_file(%s/src)" % b.repo in p["deny"]
        assert not any(rec.startswith(a[10:-1] + "/") for a in p["allow"] if a.startswith("read_file("))
        assert "GITHUB_TOKEN" not in c["env"] and not any(x.startswith("command(") for x in p["allow"])
        assert "--dangerously-skip-permissions" not in c["args"]
    t = (b.rec() / "loop/test-result.txt").read_text()
    assert "SECRET" not in t and "検査" not in t


def test_agys_own_key_is_not_given_to_the_tests(b):
    plan = PLAN.replace("=== checks/two.py", """AC-3: 鍵がない
CHECK: test -z "$GEMINI_API_KEY$GITHUB_TOKEN"
=== checks/two.py""")
    b.play("good")
    assert "関門: OK" in b.al("go", "t1", stdin=plan, env={"GEMINI_API_KEY": "k"}) and b.calls()[0]["env"]["GEMINI_API_KEY"] == "k"


# ---------- 止まる決まり ----------
def test_same_reason_twice_goes_back_to_the_person(b):
    b.go("ac2", "ac2b", "good")
    o = b.al("fix", "t1", stdin="COMMIT: %s\n- [中] 7で落ちる\n" % b.commit())
    assert "同じ理由で2回続けて落ちました（AC-2）" in o
    r = "COMMIT: %s\n- [中] まだ落ちる\n" % b.commit()
    b.al("fix", "t1", stdin=r, code=3)
    assert "人に返します" in b.out and len(b.calls()) == 2 and "人: 同じ理由" in b.al("status")
    assert "関門: OK" in b.al("fix", "t1", "--again", stdin=r)


def test_different_reason_may_continue_until_the_limit(b):
    b.go("ac2", "hid", "outside")
    o = b.al("fix", "t1", stdin="COMMIT: %s\n- [中] a\n" % b.commit())
    assert "次: Claudeが評価" in o
    o = b.al("fix", "t1", stdin="COMMIT: %s\n- [中] b\n" % b.commit())
    assert "往復の上限" in o and len(b.calls()) == 3
    b.al("fix", "t1", "--again", stdin="COMMIT: %s\n- [中] c\n" % b.commit(), code=3)
    assert len(b.calls()) == 3


def test_reviewer_can_mark_a_repeat(b):
    b.go("good", "good")
    b.al("fix", "t1", stdin="COMMIT: %s\n- [中・再] 説明がない\n" % b.commit(), code=3)
    assert "同じ理由" in b.out


def test_review_rules(b):
    b.go("good")
    c = b.commit()
    for op, text, word in (("done", "- [低] x", "コミットが、最後の回と違います"), ("done", "COMMIT: %s\n" % ("0" * 40), "最後の回と違います"), ("done", "COMMIT: %s\n1. **[中]** x" % c, "合格にできません"),
                           ("fix", "COMMIT: %s\n- [低] x" % c, "高か中の指摘がありません"), ("fix", "COMMIT: %s\n- [高] 隠し検査で落ちた" % c, "見せない検査")):
        b.al(op, "t1", stdin=text, code=1)
        assert word in b.out
    b.al("done", "t1", stdin="COMMIT: %s\n- [低] 「[高]」という語の説明\n" % c)


def test_plan_errors_start_nothing(b):
    for old, new, word in (("TEST: ", "TESTS: ", "TEST:"), ("LANG: 今の版", "LANG:", "LANG:"), ("LANG: 今の版", "LANG: 最新", "LANG の書き方"), ("PATHS: src/", "PATHS: ../x", "指定できません"), ("PATHS: src/", "PATHS: *", "指定できません"),
                           ("PATHS: src/", "PATHS: AI-USE.md", "指定できません"), ("AC-2:", "AC-1:", "番号は重ねない"), ("CHECK: python3 .loop", "確認: python3 .loop", "CHECK"), ("=== hidden\n", "", "hidden"), ("足し算", "足し算。隠し検査あり", "見せない検査")):
        b.al("go", "t1", stdin=PLAN.replace(old, new, 1), code=1)
        assert word in b.out, (new, b.out)
    b.al("go", "t1", code=2)
    b.al("go", "a b", stdin=PLAN, code=2)
    assert not b.calls() and "work/" not in b.sh("git branch")[1]


# ---------- 渡してはいけないもの ----------
def test_no_pledge_no_agy(b):
    b.pledge("no")
    b.go("good", code=1)
    assert "記録がありません" in b.out and not b.calls()
    b.pledge()
    b.go("bad", "good")
    c = b.commit()
    b.pledge("unknown")
    b.al("fix", "t1", stdin="COMMIT: %s\n- [中] x\n" % c, code=1)
    assert len(b.calls()) == 1
    b.pledge()
    assert "2回目" in b.al("fix", "t1", stdin="COMMIT: %s\n- [中] x\n" % c)  # 直したら、同じコマンドで続く


def test_data_stops(b):
    def stops(where, name):
        b.go("good", code=1)
        assert where in b.out and name in b.out and not b.calls(), b.out
    (b.repo / "d.sas7bdat").write_text("x")
    stops("gitで管理していない", "d.sas7bdat")
    b.sh("echo '*.sas7bdat' >> .git/info/exclude")
    stops("gitで管理していない", "d.sas7bdat")
    b.sh("git add -f d.sas7bdat; git commit -qm d")
    stops("今のファイル", "d.sas7bdat")
    b.sh("git rm -q d.sas7bdat; git commit -qm rm")
    stops("記録に残っているだけ", "d.sas7bdat")
    b.al("init", "--data-ok", "nai.csv", code=1)
    b.al("init", "--data-ok", "d.sas7bdat")
    assert "OWNER: 試験" in b.sh("git show HEAD:AI-USE.md")[1]
    b.sh("ln -s /etc/hosts real; echo k > .env")
    stops("gitで管理していない", "real")
    b.sh("unlink real; git add -f .env; git commit -qm k")
    stops("今のファイル", ".env")
    b.sh("git rm -q --cached .env; git commit -qm k2")  # コミットしていない鍵は作業コピーに入らないので、止めない
    assert "関門: OK" in b.go("good")


def test_uncommitted_changes_are_told_and_left_out(b):
    (b.repo / "src/old.py").write_text("def one(): return 99\n")
    (b.repo / "memo.txt").write_text("x")
    o = b.go("good")
    assert "コミットしていない変更が 2 件" in o and "作業コピーには入っていません" in o and "関門: OK" in o
    assert (b.repo / "src/old.py").read_text().endswith("99\n")


def test_failing_before_is_told_not_stopped(b):
    b.sh("echo 'def test_bad(): assert 0' > tests/test_bad.py; git add -A; git commit -qm bad")
    o = b.go("good")
    assert "着手前からあるものだけ" in o and "関門: OK" in o
    b.al("done", "t1", "--merge", stdin="COMMIT: %s\n" % b.commit())
    b.play("breakold")
    assert "テスト: tests/test_old.py::test_one" in b.al("go", "t2", stdin=PLAN) and "test_bad" not in b.out.split("落ちた理由")[1].split("---")[0]


def test_unusable_test_command_does_not_waste_a_round(b):
    b.go("good", plan=PLAN.replace("TEST: python3 -m pytest -q", "TEST: nai-command"), code=1)
    assert "テストのコマンドが" in b.out and not b.calls()


# ---------- 言語の版 ----------
def test_language_version(b):
    b.go("good", plan=PLAN.replace("今の版", "Python 3.2"), code=1)
    assert "見つかりません（あるのは: " in b.out and "別の版で代わりには試しません" in b.out and not b.calls()
    (b.t / "bin/python3.3").write_text('#!/bin/bash\nexec python3 "$@"\n')
    (b.t / "bin/python3.3").chmod(0o755)
    b.go("good", plan=PLAN.replace("今の版", "Python 3.3"), code=1)  # 名前だけの版は使わない
    o = b.go("good", plan=PLAN.replace("今の版", "python %s以上" % NOW))
    assert "版: Python " + NOW in o and "動かす版は Python " + NOW in b.calls()[0]["args"][-1]


@pytest.mark.skipif(not PY39, reason="Python 3.9 がない")
def test_code_that_breaks_on_the_old_version_fails(b):
    plan = PLAN.replace("今の版", "Python 3.9").replace("python3 -m pytest -q", "python3 -m unittest discover -s tests").replace("=== checks", "AC-3: 前のコードも読める\nCHECK: python3 .loop/checks/loads.py\n=== checks", 1)
    o = b.go("new310", plan=plan)
    assert "関門: NG" in o and "AC-3" in o and "old.py TypeError" in o
    o = b.go("new310", name="t2", plan=plan.replace("Python 3.9", "今の版"))
    assert "AC-3: OK" in o  # 版を決めないと気づけない
    assert "関門: OK" in b.go("good", name="t3", plan=plan)


@pytest.mark.skipif(not shutil.which("Rscript"), reason="R がない")
def test_r(b):
    rv = b.sh("Rscript --vanilla -e 'cat(as.character(getRversion()))'")[1]
    form = re.search(r"-----\n(# 計画.*?)-----", b.al("check", "r", code=None), re.S)[1]
    plan = re.sub(r"=== hidden\n.*", "=== hidden\nRscript -e 'source(\"R/my_ci.R\"); stopifnot(length(my_ci(1:9)) == 2)'\n", form, flags=re.S).replace("R 4.3", "R " + ".".join(rv.split(".")[:2]))
    o = b.go("rz", "r", plan=plan)
    assert "落ちた理由:\n  - AC-1\n  - AC-2\n" in o, o  # t の代わりに z を使った区間
    o = b.al("fix", "t1", stdin="COMMIT: %s\n- [高] 標本が小さいと狭すぎる\n" % b.commit())
    assert "関門: OK" in o and "R " + rv in o


@pytest.mark.skipif(not shutil.which("Rscript"), reason="R がない")
def test_r_version_on_mac(b):
    """Mac の R は -e の中身を sh の echo に通し、\\\\1 が制御文字に化ける。同じ化け方をする Rscript で確かめる"""
    (b.t / "bin/Rscript").write_text('#!/bin/bash\na=(); for x in "$@"; do a+=("$(printf %%b "$x")"); done; exec "%s" "${a[@]}"\n' % shutil.which("Rscript"))
    (b.t / "bin/Rscript").chmod(0o755)
    assert b.sh("""Rscript --vanilla -e 'cat(sub("(4).*", "\\\\1", "4"))' | od -An -tx1""")[1].strip() == "01"
    rv = re.search(r"\d+\.\d+", b.sh("Rscript --version 2>&1")[1])[0]
    assert re.search(r"使える版:.*R .*%s" % re.escape(rv), b.al("check"))


def test_cmdstan_place_is_passed(b):
    d = b.home / ".cmdstan/cmdstan-2.36.0"
    (d / "bin").mkdir(parents=True)
    (d / "makefile").write_text("CMDSTAN_VERSION := 2.36.0\n")
    plan = PLAN.replace("今の版", "Python %s、CmdStan 2.36" % NOW)
    b.go("good", plan=plan, code=1)
    (d / "bin/stanc").write_text("")
    (d / "bin/stanc").chmod(0o755)
    assert "CmdStan 2.36.0" in b.go("good", plan=plan) and b.calls()[0]["env"]["CMDSTAN"] == str(d.resolve())


# ---------- 見る、やめる ----------
def test_show_pages(b):
    o = b.go("big")
    assert "差分は長いので" in o and len(o) < 3000
    pages, n = "", 1
    while True:
        o = b.al("show", "t1", "--page", str(n))
        assert len(o.encode()) < 21000
        pages += o
        if "ここまで" in o:
            break
        n += 1
    assert n > 2 and "x899 = " in pages and "SECRET 42" in pages and "=== 着手前のテスト" in pages
    b.al("show", "t1", "--page", str(n + 1), code=2)


def test_stop_kills_and_keeps_a_copy(b):
    b.play("hang")
    b.al("go", "t1", stdin=PLAN, env={"BASH_DEFAULT_TIMEOUT_MS": "24000"})
    b.al("stop", "t1")
    time.sleep(1)
    assert str(b.t) not in b.sh("ps -eo args | grep -E 'agy|__work' | grep -v grep")[1] and "work/t1" not in b.sh("git branch")[1]
    b.go("good")
    b.al("stop", "t1")
    assert any("def add" in p.read_text() for p in (b.state / "records").glob("*/t1.done-*-stop/changes.patch"))
    assert "関門: OK" in b.go("good")


def test_time_limit(b):
    (b.share / "config").write_text("AGY_MINUTES=-2\nTEST_MINUTES=1\nへんな行\n")
    o = b.go("hang", code=None)
    assert "初期値で続けます" in o
    b.al("stop", "t1", code=None)
    o = b.go("good", name="t2", plan=PLAN.replace("TEST: python3 -m pytest -q", "TEST: true\nMINUTES: 0.03").replace("CHECK: python3 .loop", "CHECK: sleep 9; python3 .loop"), code=1)
    assert "MINUTES は分を数字で" in o


def test_two_repos_and_a_deleted_one(b):
    b.go("good")
    other = b.t / "other"
    b.sh("cp -R '%s' '%s'; cd '%s'; rm -r .git/worktrees; git branch -D work/t1" % (b.repo, other, other))
    b.play("good")
    b.al("go", "t1", stdin=PLAN, cwd=other)
    shutil.rmtree(other)
    o = b.al("status")
    assert "もうありません" in o and "1回目を評価" in o


def test_fence(b):
    """囲いの代役で、渡す設定の形だけを確かめる（本物は Mac にしかない）"""
    (b.t / "bin/sandbox-exec").write_text('#!/bin/bash\nprintf "%s\\n" "$2" >> "$FAKE/prof"; shift 2; exec "$@"\n')
    (b.t / "bin/sandbox-exec").chmod(0o755)
    assert "関門: OK" in b.go("good")
    p = (b.fake / "prof").read_text().splitlines()[0]
    assert p.count("(") == p.count(")") and '(subpath "%s")' % (b.state.resolve() / "records") in p.split("(deny file-read*")[1] and str(b.repo / "src") in p
    assert ".ssh" in p and str(b.state.resolve() / "work") in p.split("(allow file-write*")[1].split("(deny")[0]


# ---------- はじめに ----------
def test_init_on_a_terminal(b, tmp_path):
    new = tmp_path / "new"
    new.mkdir()
    exe = "~/.local/bin/agy-loop"
    code, o = b.tty(exe + " init", ["n"], cwd=new)
    assert code == 1 and not (new / ".git").exists()
    code, o = b.tty(exe + " init", ["y", "会社", "たぶん", "はい", "上長、12月", "後任"], cwd=new)
    assert code == 0 and o.count("確かめましたか") == 2
    assert "AI_OK: yes\nAI_OK_BASIS: 上長、12月\nSUCCESSOR: 後任" in b.sh("git show HEAD:AI-USE.md", cwd=new)[1]
    b.al("init", "--owner", "a", "--ai-ok", "yes", "--successor", "b", cwd=new, code=0)  # 前の答えのうち、書いていないものは残る
    assert "上長" in b.sh("git show HEAD:AI-USE.md", cwd=new)[1]
    b.al("init", "--ai-ok", "たぶん", code=2)
    b.al("init", cwd=b.home, code=1)
    (new / "AI-USE.md").write_text("別の内容")
    b.al("init", "--owner", "a", "--ai-ok", "no", "--successor", "b", cwd=new, code=1)


def test_init_needs_answers_from_a_person(b, tmp_path):
    new = tmp_path / "new"
    new.mkdir()
    b.al("init", cwd=new, code=2)
    b.al("init", "--owner", "a", "--ai-ok", "yes", "--successor", "b", cwd=new, code=2)
    assert not (new / "AI-USE.md").exists()


def fake_claude(b, version="2.1.358"):
    (b.t / "bin/claude").write_text('#!/bin/bash\n[ "$1" = --version ] && { echo "%s (Claude Code)"; exit; }\nprintf "%%s\\n" "$PWD" "$@" > "$FAKE/claude"\n' % version)
    (b.t / "bin/claude").chmod(0o755)


def test_hands(b):
    fake_claude(b)
    code, o = b.tty("~/.local/bin/agy-loop hands", [], cwd=b.repo / "src")
    a = (b.fake / "claude").read_text().split("\n")
    assert code == 0 and "文字を打てません" in o and a[:10] == [str(b.repo), "remote-control", "--name", "my repo", "--spawn", "same-dir", "--permission-mode", "auto", "--settings", a[9]]
    s = json.loads(Path(a[9]).read_text())
    assert s["permissions"]["allow"] == ["Bash(~/.local/bin/agy-loop *)", "Bash(%s/.local/bin/agy-loop *)" % b.home.resolve()]
    assert "Bash(git push *)" in s["permissions"]["deny"] and "Bash(~/.local/bin/agy-loop init *)" in s["permissions"]["deny"]
    assert not (b.home / ".claude").exists()
    os.unlink(b.fake / "claude")
    fake_claude(b, "2.1.300")
    assert b.tty("~/.local/bin/agy-loop hands", [])[0] == 1 and not (b.fake / "claude").exists()
    assert "--permission-mode dontAsk" in b.al("hands", "x", "--mode", "dontAsk", "--print")
    b.al("hands", "--mode", "bypassPermissions", code=2)


def test_hands_asks_once(b):
    fake_claude(b)
    b.sh("git rm -q AI-USE.md; echo 1 > s.csv; git add -A; git commit -qm x")
    code, o = b.tty("~/.local/bin/agy-loop hands", ["自分", "はい", "自分", "未定", "n"])
    assert code == 1 and "本物のデータが混ざっている" in o and not (b.fake / "claude").exists()
    code, o = b.tty("~/.local/bin/agy-loop hands", ["y"])
    assert code == 0 and "- s.csv" in b.sh("git show HEAD:AI-USE.md")[1] and (b.fake / "claude").exists()
    assert "?" not in b.tty("~/.local/bin/agy-loop hands", [])[1].replace("？", "?")


def test_check_and_practice(b, tmp_path):
    o = b.al("check")
    assert "止まる理由: なし" in o and "計画書の型（python）" in o and "src/old.py" in o and "=== hidden" in o and len(o) < 5000
    (b.fake / "loggedout").write_text("")
    assert "agy login" in b.al("check", code=1)
    os.unlink(b.fake / "loggedout")
    for k in ("r", "stan"):
        assert "計画書の型（%s）" % k in b.al("check", k)
    p = tmp_path / "練習 1"
    assert "hands" in b.al("practice", str(p), cwd=tmp_path)
    assert "止まる理由: なし" in b.al("check", cwd=p) and b.sh("git status --porcelain", cwd=p)[1] == ""
    b.al("practice", str(p), cwd=tmp_path, code=1)
    b.al("practice", "inner", code=1)
    b.sh("git -c protocol.file.allow=always submodule add -q '%s' sub" % p)
    b.al("check", cwd=b.repo / "sub", code=1)


# ---------- 使い方、入れる、外す ----------
def test_help(b):
    o = b.al("--help")
    ops = re.findall(r"^  ([a-z]+)  ", o, re.M)
    assert len(ops) == 11
    for x in ops + ["install"]:
        assert ("agy-loop " + x) in b.al(x, "--help") and b.al("help", x) == b.out and b.al(x, "a", "-h") == b.out
        b.al(x, "--nope", code=2)
    assert re.fullmatch(r"agy-loop \d+\.\d+\.\d+\n", b.al("--version"))
    b.al("nope", code=2)
    assert "すべて最新" in b.sh('bash "%s/scripts/install.sh"' % KIT)[1]


def test_uninstall(b):
    b.go("good")
    b.al("uninstall", code=1)
    b.al("stop", "t1")
    assert "agy-loop" in b.al("uninstall", "--dry-run")
    b.al("uninstall", code=1)
    code, o = b.tty("~/.local/bin/agy-loop uninstall", ["y"])
    assert code == 0 and not (b.home / ".local/bin/agy-loop").exists() and (b.state / "history.csv").exists()
    b.sh('bash "%s/scripts/install.sh"' % KIT)
    assert b.tty("~/.local/bin/agy-loop uninstall --purge", ["y"])[0] == 0 and not b.state.exists() and not b.share.exists()
    assert sorted(p.name for p in b.home.iterdir()) == [".gitconfig", ".local"]


@pytest.mark.skipif(not os.path.isdir("/proc/self/fd"), reason="/proc がない")
def test_fence_keeps_the_output(b):
    """Macの囲いは、読み書きを止めた場所にある出力先まで使えなくする（4.0.0 の不具合）。同じ動きの代役で確かめる"""
    (b.t / "bin/sandbox-exec").write_text('''#!/usr/bin/env python3
import json, os, re, sys
prof, cmd, to = sys.argv[2], sys.argv[3:], os.readlink("/proc/self/fd/1")
sub = lambda t: [json.loads(x) for x in re.findall(r'[(]subpath ("(?:[^"\\\\]|\\\\.)*")[)]', t)]
ok, no = prof.split("(allow file-write*")[1].split("(deny file-read*")[0], prof.split("(deny file-read*")[1].split("(deny process-exec")[0]
under = lambda ps: any(to == p or to.startswith(p + "/") for p in ps)
if under(sub(no)) or not under(sub(ok)):
    os.close(1); os.close(2)
os.execvp(cmd[0], cmd)
''')
    (b.t / "bin/sandbox-exec").chmod(0o755)
    o = b.go("good")
    assert "関門: OK" in o and "exit code: 0" in (b.rec() / "round-1/test.txt").read_text() and "8" in (b.rec() / "round-1/AC-2.txt").read_text()


@pytest.mark.skipif(not os.environ.get("V31"), reason="3.1.0 の一式（V31=フォルダ）がない")
def test_upgrade_from_3(tmp_path):
    b = Box(tmp_path)
    shutil.rmtree(b.home / ".local")
    assert b.sh('bash "%s/scripts/install.sh" --yes' % os.environ["V31"])[0] == 0
    (b.share / "config").write_text("MAX_ROUND=2\nRUNNER_LIMIT_MIN=20\n")
    (b.share / "rules/allow.local.txt").write_text("read_url(x.example)\n")
    (b.home / ".local/bin/other").write_text("mine")
    b.old_repo_31 = b.sh("git init -q; git commit -q --allow-empty -m a; ~/.local/bin/agy-loop init --owner a --ai-ok yes --basis b --successor c --commit; ~/.local/bin/agy-loop start x")
    assert b.old_repo_31[0] == 0, b.out
    assert b.sh('bash "%s/scripts/install.sh"' % KIT)[0] == 1 and "作業が残っています" in b.out
    b.sh("~/.local/bin/agy-loop abandon x --yes")
    before = {str(p.relative_to(b.home)) for p in (b.state / "records").rglob("*") if p.is_file()}
    assert before and b.sh('bash "%s/scripts/install.sh" --dry-run' % KIT)[0] == 0 and "片づける" in b.out and b.sh("~/.local/bin/agy-loop --version")[1].startswith("agy-loop 3.1")
    assert b.sh('bash "%s/scripts/install.sh"' % KIT)[0] == 0, b.out
    left = {str(p.relative_to(b.home)) for p in b.home.rglob("*") if p.is_file()}
    assert before <= left and "4.0.1" in b.al("--version")
    assert not [p for p in left if re.search(r"share/agy-loop/(lib|libexec|rules)/|\.claude/agents|VERSION", p) and "backup" not in p]
    assert [p for p in left if "backup" in p and p.endswith("agents/agy-runner.md")] and (b.home / ".local/bin/other").read_text() == "mine"
    assert (b.share / "config").read_text() == "MAX_ROUND=2\nAGY_MINUTES=20\n" and (b.share / "allow.local.txt").read_text() == "read_url(x.example)\n"
    (b.repo / "src").mkdir()
    (b.repo / "src/a.py").write_text("")
    b.sh("git add -A; git commit -qm a")
    o = b.go("good")
    assert "上限 2" in o and "関門: OK" in o and "read_url(x.example)" in b.calls()[0]["conf"]["permissions"]["allow"]
