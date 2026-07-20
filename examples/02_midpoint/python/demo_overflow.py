"""教材デモ: 「テストが緑でも仕様は全域で壊れている」を数で見せる。

素朴版の中点は、現実的な配列サイズだけをランダムに踏むと契約違反ゼロ（＝テストは緑）。
ところが全 uint32 域を踏むと、大量に契約違反が見つかる。Lean はこの全域を
証明で一括カバーするので、素朴版の欠陥を反例として突きつけられる。

実行:
    uv run python examples/02_midpoint/python/demo_overflow.py
"""

import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "src"))
from midpoint import M, mid_naive, mid_safe  # noqa: E402

TRIALS = 2_000_000


def contract_holds(mid: int, lo: int, hi: int) -> bool:
    return lo <= mid <= hi


def survey(name: str, hi_max: int) -> None:
    rng = random.Random(0)
    bad_naive = bad_safe = 0
    for _ in range(TRIALS):
        lo = rng.randint(0, hi_max)
        hi = rng.randint(lo, hi_max)
        if not contract_holds(mid_naive(lo, hi), lo, hi):
            bad_naive += 1
        if not contract_holds(mid_safe(lo, hi), lo, hi):
            bad_safe += 1
    pct = 100 * bad_naive / TRIALS
    print(f"[{name}] {TRIALS}件中の契約違反 — naive={bad_naive} ({pct:.1f}%)  safe={bad_safe}")


if __name__ == "__main__":
    print("契約 lo ≤ mid ≤ hi の違反率を、入力範囲を変えて調べる:\n")
    survey("現実的サイズ lo,hi ≤ 2^20", 2**20)
    survey("全 uint32 域   lo,hi < 2^32", M - 1)
    print(
        "\n→ 現実的サイズでは naive も違反ゼロ（単体テスト・property test は緑）。\n"
        "  だが全域では naive が大量に破綻する。Lean はこの全域を証明でカバーし、\n"
        "  反例 lo = hi = 2^31（mid = 0 < lo）を突きつける。"
    )
