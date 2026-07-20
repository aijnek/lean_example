"""教材デモ: 「col < W を守らないと ID が衝突する」を数で見せる。

正本準拠（col < W）なら pack は単射で衝突ゼロ（Lean で全域証明済み）。
ガードを外して col が幅 W を超えうる状態でセルを生成すると、別セルが同じ ID に潰れる。
その衝突件数を数えて対比する。

実行:
    uv run python examples/05_gridkey/python/demo_gridkey.py
"""

import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "src"))
from gridkey import W, pack  # noqa: E402

TRIALS = 200_000


def count_collisions(col_max: int) -> int:
    """ランダムなセルを生成し、異なるセルが同じ ID に化けた件数を数える。"""
    rng = random.Random(0)
    seen: dict[int, tuple[int, int]] = {}
    collisions = 0
    for _ in range(TRIALS):
        r = rng.randint(0, 100)
        c = rng.randint(0, col_max)
        key = pack(r, c)
        if key in seen and seen[key] != (r, c):
            collisions += 1
        else:
            seen[key] = (r, c)
    return collisions


def main() -> None:
    print(f"グリッド幅 W = {W}。{TRIALS} 件のランダムなセルで ID 衝突を数える:\n")
    print(f"[正本準拠 col < W ]  衝突件数 = {count_collisions(W - 1)}（Lean が単射を全域証明）")
    print(f"[ガード無し col ≤ 2W]  衝突件数 = {count_collisions(2 * W)}")
    print(
        "\n→ col < W を守れば pack は単射で衝突ゼロ。ガードを落として col が幅を超えると、\n"
        "  別セルが同じ ID に潰れて復元できなくなる。Lean はこの前提の要否を\n"
        "  『あらゆる (r, c)』について証明と反例で明確にする。"
    )


if __name__ == "__main__":
    main()
