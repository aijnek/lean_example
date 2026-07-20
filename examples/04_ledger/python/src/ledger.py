"""台帳（2 口座間の送金）の Python 実装（例4）。

正本は `lean/Ledger.lean`。中核の不変条件は「総額は保存される
（お金は口座間を移動するだけで増減しない）」で、Lean は**あらゆる操作列**について
これを帰納法で証明している。

Lean の `Nat` の引き算は 0 で頭打ち（truncated subtraction）なので、
Python では `max(x - y, 0)` で同じ意味を再現する。
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class State:
    a: int
    b: int


# 操作は (方向, 金額) のタプル。方向は "aToB" / "bToA"。
Op = tuple[str, int]


def total(s: State) -> int:
    """台帳の総額（保存されるべき不変量）。"""
    return s.a + s.b


def step(s: State, op: Op) -> State:
    """正しい 1 ステップ。送金額を残高でクランプするので総額を保存する。

    正本 `Ledger.step` に一致。
    """
    kind, amt = op
    if kind == "aToB":
        m = min(amt, s.a)
        return State(s.a - m, s.b + m)
    elif kind == "bToA":
        m = min(amt, s.b)
        return State(s.a + m, s.b - m)
    raise ValueError(f"unknown op: {kind}")


def step_bad(s: State, op: Op) -> State:
    """バグ版（欠陥あり・教材用）。送金額を残高でクランプしない。

    借方は truncated subtraction で 0 止まり、貸方には満額が足されるため、
    残高不足の送金で総額が増えてしまう。Lean `runBad_not_conservative` で反証済み。
    """
    kind, amt = op
    if kind == "aToB":
        return State(max(s.a - amt, 0), s.b + amt)
    elif kind == "bToA":
        return State(s.a + amt, max(s.b - amt, 0))
    raise ValueError(f"unknown op: {kind}")


def run(s: State, ops: list[Op]) -> State:
    """正本準拠の step で操作列を順に適用する。"""
    for op in ops:
        s = step(s, op)
    return s


def run_bad(s: State, ops: list[Op]) -> State:
    """バグ版 step_bad で操作列を順に適用する。"""
    for op in ops:
        s = step_bad(s, op)
    return s
