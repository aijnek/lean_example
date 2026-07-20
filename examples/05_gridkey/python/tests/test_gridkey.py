"""例5 のテスト: Lean で証明した往復・非衝突を実装について検証する。

Lean の証明は「あらゆる (r, c) での保証」。こちらは実装がその性質を守る確認と、
前提 col < W を落とすと衝突が起きることの固定テスト。
"""

from hypothesis import given
from hypothesis import strategies as st

from gridkey import W, pack, unpack

rows = st.integers(min_value=0, max_value=10_000_000)
cols = st.integers(min_value=0, max_value=W - 1)  # col < W


@given(rows, cols)
def test_roundtrip(r: int, c: int) -> None:
    # Lean: theorem roundtrip (hc : c < W) : unpack (pack r c) = (r, c)
    assert unpack(pack(r, c)) == (r, c)


@given(rows, cols, rows, cols)
def test_injective(r1: int, c1: int, r2: int, c2: int) -> None:
    # Lean: theorem pack_injective (c1 c2 < W) : pack r1 c1 = pack r2 c2 → (r1,c1)=(r2,c2)
    if pack(r1, c1) == pack(r2, c2):
        assert (r1, c1) == (r2, c2)


def test_collision_without_guard() -> None:
    """Lean が突きつける反例: col < W を破ると別セルが同じ ID に化ける。

    (row=0, col=W) と (row=1, col=0) はどちらも id = W。
    """
    assert pack(0, W) == pack(1, 0)
    # ゆえに ID からは元のセルを復元できない（衝突）。
    assert unpack(pack(0, W)) != (0, W)
