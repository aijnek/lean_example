"""教材デモ: 素朴な実装（naive_pay）が正本オラクルに落ちることを見せる。

自然言語仕様を素直に実装すると、Lean が暴いた「非単調」の欠陥のせいで
golden.json と食い違う。正しい実装 pay は全件一致する。

実行:
    uv run python python/demo_bug.py
"""

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "src"))
from discount import naive_pay, pay  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
GOLDEN = json.loads((ROOT / "oracle" / "golden.json").read_text(encoding="utf-8"))


def report(name: str, fn) -> None:
    mismatches = [(c["amount"], fn(c["amount"]), c["pay"]) for c in GOLDEN if fn(c["amount"]) != c["pay"]]
    print(f"[{name}] {len(GOLDEN) - len(mismatches)}/{len(GOLDEN)} 一致", end="")
    if mismatches:
        a, got, exp = mismatches[0]
        print(f" — 例: amount={a} 実装={got} 期待={exp}（差 {got - exp}）")
    else:
        print(" — 全件一致 ✓")


if __name__ == "__main__":
    report("naive_pay（素朴・欠陥）", naive_pay)
    report("pay（累進・正本準拠）", pay)
