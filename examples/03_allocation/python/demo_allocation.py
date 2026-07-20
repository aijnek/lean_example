"""教材デモ: 「素朴な割り勘は静かにお金を溶かす」を数で見せる。

正本準拠の allocate は常に合計を保存する（Lean で全域証明済み）。
素朴版 naive_allocate は余りを捨てるため、ランダムな配分で合計が total に届かない。
その「消えた円」の総額を数えて対比する。

実行:
    uv run python examples/03_allocation/python/demo_allocation.py
"""

import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "src"))
from allocate import allocate, naive_allocate  # noqa: E402

TRIALS = 100_000


def main() -> None:
    rng = random.Random(0)
    lost_naive = lost_safe = 0
    mismatch_naive = 0
    for _ in range(TRIALS):
        total = rng.randint(0, 100_000)
        n = rng.randint(1, 50)
        d = total - sum(naive_allocate(total, n))
        lost_naive += d
        if d != 0:
            mismatch_naive += 1
        lost_safe += total - sum(allocate(total, n))

    print(f"{TRIALS} 件のランダム配分（total ≤ 10万, n ≤ 50）:\n")
    print(f"[naive]  合計が total に届かなかった回数 = {mismatch_naive} / {TRIALS}")
    print(f"[naive]  消えた円の総額               = {lost_naive} 円")
    print(f"[safe ]  消えた円の総額               = {lost_safe} 円（Lean が全域で保存を証明）")
    print(
        "\n→ 素朴な割り勘は「余りを捨てる」だけで大量の端数を溶かす。\n"
        "  正本準拠版は total%n を先頭に配り直すので合計はぴったり保存され、\n"
        "  Lean はそれを『あらゆる (total, n)』について証明でカバーする。"
    )


if __name__ == "__main__":
    main()
