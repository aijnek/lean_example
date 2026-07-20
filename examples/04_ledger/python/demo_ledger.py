"""教材デモ: 「テストが示せるのはバグの“存在”、証明が与えるのは“不在”」。

Dijkstra:「テストはバグの存在は示せるが、不在は示せない」。
不変条件=台帳の総額保存。この例の肝は、バグ版を捕まえることではない
（下で見るとおり、ランダムな操作列テストはバグ版を難なく捕まえる）。
肝は **正しい実装が「あらゆる操作列」で不変条件を保つ**ことを、
サンプリングではなく帰納法の証明で保証できる点にある。

  1. 手で選んだ正常系（残高内だけの送金列）は、バグ版でも緑になる（見逃し）。
  2. ランダムな操作列を大量に試せば、バグ版の欠陥（存在）は見つかる。
     しかし正しい実装が緑でも、それは「全操作列で成り立つ」証明にはならない。
  3. Lean は操作列への帰納法で、全操作列での保存を一度に証明する（不在の保証）。

実行:
    uv run python examples/04_ledger/python/demo_ledger.py
"""

import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "src"))
from ledger import State, run, run_bad, total  # noqa: E402

TRIALS = 200_000


def main() -> None:
    # ① 手選びの正常系（残高内だけ）: バグ版でも緑（見逃し）
    s0 = State(a=100, b=50)
    within = [("aToB", 30), ("bToA", 20), ("aToB", 10)]  # どれも残高以内
    print("① 手選びの正常系テスト（残高内だけの送金列）:")
    print(f"   bad 版でも総額保存 = {total(run_bad(s0, within)) == total(s0)}"
          f"（緑になり、バグを見逃す）\n")

    # ② ランダム操作列: バグ版の欠陥（存在）は見つかる／正しい版は一度も壊れない
    rng = random.Random(0)
    broke_bad = broke_ok = 0
    for _ in range(TRIALS):
        st0 = State(a=rng.randint(0, 100), b=rng.randint(0, 100))
        seq = [
            (rng.choice(["aToB", "bToA"]), rng.randint(0, 200))
            for _ in range(rng.randint(1, 10))
        ]
        if total(run_bad(st0, seq)) != total(st0):
            broke_bad += 1
        if total(run(st0, seq)) != total(st0):
            broke_ok += 1
    print(f"② ランダム操作列 {TRIALS} 件の総額保存違反:")
    print(f"   bad={broke_bad}（存在は見つかる）  ok={broke_ok}（正しい版は一度も壊れない）\n")

    print(
        "→ テストが捕まえられるのはバグの『存在』（②の bad）。\n"
        "  正しい実装が緑（②の ok=0）でも、それは有限個の列を試しただけで\n"
        "  『あらゆる操作列で保存』の保証ではない。Lean は操作列への帰納法で\n"
        "  全操作列での保存を一度に証明する——これが証明にしか出せない『不在』の保証。"
    )


if __name__ == "__main__":
    main()
