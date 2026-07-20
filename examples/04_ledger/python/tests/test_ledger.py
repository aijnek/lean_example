"""例4 の肝: テストと証明の食い違いを pytest 上で可視化する。

- 正本準拠版は、ランダムな操作列でも総額を保存する（Lean `run_preserves` の実装側検証）。
- バグ版は、手選びの「残高内だけの送金列」では総額保存が成り立ってしまう（緑=見逃し）。
- しかし Lean が全操作列を見て見つけた反例（残高不足の送金）は、実装にも実在する。

Lean の証明は「あらゆる操作列での保証」、テストは「人間が選んだ有限個の列での確認」という
違いを、同じ不変条件（総額保存）に対して並べて体験できる。
"""

from hypothesis import given, settings
from hypothesis import strategies as st

from ledger import State, run, run_bad, step_bad, total

amounts = st.integers(min_value=0, max_value=10_000)
ops = st.lists(
    st.tuples(st.sampled_from(["aToB", "bToA"]), amounts),
    max_size=30,
)
states = st.builds(State, amounts, amounts)


@given(states, ops)
@settings(max_examples=500)
def test_correct_preserves_total(s0: State, sequence: list) -> None:
    """正本準拠版は、あらゆるランダム操作列で総額を保存する。

    Lean: theorem run_preserves : total (run s ops) = total s
    """
    assert total(run(s0, sequence)) == total(s0)


def test_bad_looks_green_on_within_balance_ops() -> None:
    """バグ版でも「残高の範囲内だけの送金」を手で並べると総額は保存される（緑）。

    このような正常系だけのユニットテストは、バグを一度も踏まずに通ってしまう。
    """
    s0 = State(a=100, b=50)
    within_balance = [("aToB", 30), ("bToA", 20), ("aToB", 10)]  # どれも残高以内
    assert total(run_bad(s0, within_balance)) == total(s0)


def test_bad_hidden_bug_from_lean_counterexample() -> None:
    """Lean が全操作列を見て見つけた反例が、実装にも実在することを固定する。

    残高 5 の口座から 10 を送ると、借方は 0 止まり(5 しか減らない)・貸方は満額 +10 で、
    総額が 5 → 10 に増える（無から 5 円が生まれる）。
    """
    s0 = State(a=5, b=0)
    bad = run_bad(s0, [("aToB", 10)])
    assert total(bad) == 10
    assert total(bad) != total(s0)
    # 同じ入力でも正本準拠版は総額を保存する。
    assert total(run(s0, [("aToB", 10)])) == total(s0)
    # 1 ステップでも壊れることを直接確認。
    assert total(step_bad(s0, ("aToB", 10))) != total(s0)
