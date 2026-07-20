"""例3 のテスト: Lean で証明した性質を実装について検証する。

Lean の証明は仕様（正本）が正しいことの全域保証。こちらは Python 実装が
その性質を守っていることの確認。素朴版が保存を破ることも固定テストで押さえる。
"""

from hypothesis import given
from hypothesis import strategies as st

from allocate import allocate, naive_allocate

totals = st.integers(min_value=0, max_value=10_000_000)
counts = st.integers(min_value=1, max_value=1000)


@given(totals, counts)
def test_conservation(total: int, n: int) -> None:
    # Lean: theorem shares_sum : (shares total n).sum = total
    assert sum(allocate(total, n)) == total


@given(totals, counts)
def test_fairness(total: int, n: int) -> None:
    # Lean: theorem dist_bounds : 全要素が q または q+1（⇒ 差 ≤ 1）
    shares = allocate(total, n)
    assert max(shares) - min(shares) <= 1


def test_naive_loses_money() -> None:
    """Lean が全域を見て突きつける欠陥が、実装にも実在することを固定する。

    1000 円を 3 人に素朴配分すると合計 999 円（1 円が消える）。
    """
    assert sum(naive_allocate(1000, 3)) == 999
    assert sum(naive_allocate(1000, 3)) != 1000
    # 同じ入力でも正本準拠版はぴったり保存する。
    assert sum(allocate(1000, 3)) == 1000
