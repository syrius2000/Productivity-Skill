# 計画書の LANG の版で、src/ の全ファイルが読み込めるか。前からあるコードが壊れていないかも、ここでわかる
# 読み込むと処理が走る実行用のファイルは、後ろに並べて外す: python3 .loop/checks/loads.py run_all.py
import importlib
import re
import sys
from pathlib import Path

want = re.search(r"^LANG:.*?python *([0-9]+)[.]([0-9]+)", Path(".loop/plan.md").read_text(encoding="utf-8"), re.M | re.I)
bad = bool(want) and sys.version_info[:2] != (int(want.group(1)), int(want.group(2)))
print("Python", sys.version.split()[0], "NG 計画と違う版" if bad else "")
sys.path.insert(0, "src")
count = 0
for path in sorted(Path("src").rglob("*.py")):
    rel = path.relative_to("src")
    parts = [p for p in rel.with_suffix("").parts if p != "__init__"]
    if not parts or parts[-1] == "__main__" or rel.as_posix() in sys.argv[1:]:
        continue
    count += 1
    try:
        importlib.import_module(".".join(parts))
        print("OK", rel)
    except BaseException as e:  # SystemExit も失敗として数える
        print("NG", rel, type(e).__name__, e)
        bad = True
sys.exit(1 if bad or count == 0 else 0)
