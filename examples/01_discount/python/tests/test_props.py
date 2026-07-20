"""性質（プロパティ）テスト。

Lean で「定理として証明した」性質を、Python 実装についても
無数のランダム入力で検証する。Lean の証明は仕様が正しいことの保証、
こちらは実装が仕様の性質を守っていることの保証。
"""

from hypothesis import given, strategies as st

from discount import pay

amounts = st.integers(min_value=0, max_value=10_000_000)


@given(amounts)
def test_pay_le_amount(a: int) -> None:
    # Lean: theorem pay_le_amount (a) : pay a ≤ a
    assert pay(a) <= a


@given(amounts, amounts)
def test_pay_monotone(a: int, b: int) -> None:
    # Lean: theorem pay_monotone (h : a ≤ b) : pay a ≤ pay b
    lo, hi = sorted((a, b))
    assert pay(lo) <= pay(hi)


def test_boundaries() -> None:
    # Lean: example : pay 10000 = 10000, pay 30000 = 29000, ...
    assert pay(9999) == 9999
    assert pay(10000) == 10000
    assert pay(30000) == 29000
    assert pay(50000) == 47000
