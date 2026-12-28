"""agy-loop の軽い確認。通しの試験は tests/agy_loop/check_loop.py（代役のagyを使い、1〜2分）。"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / ".agents/skills/agy-loop"
TOOL = SKILL / "scripts/agy-loop"


def _run(home: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "HOME": str(home)}
    return subprocess.run([sys.executable, "-I", str(TOOL), *args], capture_output=True, text=True, env=env, cwd=home, stdin=subprocess.DEVNULL, timeout=60)


def test_every_operation_has_help(tmp_path: Path) -> None:
    overview = _run(tmp_path, "--help").stdout
    operations = re.findall(r"^  ([a-z]+)  ", overview, re.M)
    assert {"go", "fix", "done"} <= set(operations)
    for name in operations:
        assert f"agy-loop {name}" in _run(tmp_path, name, "--help").stdout
    assert list(tmp_path.iterdir()) == []


def test_versions_agree(tmp_path: Path) -> None:
    version = _run(tmp_path, "--version").stdout.split()[-1]
    assert f'version: "{version}"' in (SKILL / "SKILL.md").read_text(encoding="utf-8")


def test_install_dry_run_changes_nothing(tmp_path: Path) -> None:
    assert _run(tmp_path, "install", "--dry-run").returncode == 0
    assert list(tmp_path.iterdir()) == []


def test_skill_stays_short_and_warns_first() -> None:
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert len(skill.splitlines()) <= 60
    for name in ("SKILL.md", "README.md"):
        head = "\n".join((SKILL / name).read_text(encoding="utf-8").splitlines()[:12])
        assert "患者データ" in head and "社外秘" in head and "対象外" in head
