"""例2 の肝: テストと証明の食い違いを pytest 上で可視化する。

- 現実的な配列サイズだけを踏むテストは、素朴版でも「緑」になる（バグを見逃す）。
- 安全版は全 uint32 域で契約を満たす（Lean `midSafe_in_range` の実装側検証）。
- しかし素朴版には、Lean が全域を見て見つけた反例が実在する。

Lean の証明は「あらゆる値での保証」、テストは「人間が選んだ点での確認」という
違いを、同じ契約 lo ≤ mid ≤ hi に対して並べて体験できる。
"""

from hypothesis import given, settings
from hypothesis import strategies as st

from midpoint import M, mid_naive, mid_safe


def contract_holds(mid: int, lo: int, hi: int) -> bool:
    """中点の契約: lo ≤ mid ≤ hi。"""
    return lo <= mid <= hi


# --- 現実的な配列サイズ（〜100万要素）だけを踏む property test ---
realistic = st.integers(min_value=0, max_value=2**20)


@given(realistic, realistic)
@settings(max_examples=500)
def test_both_green_on_realistic_sizes(a: int, b: int) -> None:
    """人間が選びがちな「現実的サイズ」では、素朴版すら契約を満たす（＝緑）。

    このテストが PASS することこそが問題の再現。単体テストや property test
    だけでは、素朴版の致命的なオーバーフローバグを一度も踏まない。
    """
    lo, hi = sorted((a, b))
    assert contract_holds(mid_naive(lo, hi), lo, hi)
    assert contract_holds(mid_safe(lo, hi), lo, hi)


# --- 全 uint32 域を踏む property test ---
uint32 = st.integers(min_value=0, max_value=M - 1)


@given(uint32, uint32)
@settings(max_examples=1000)
def test_safe_holds_for_all_uint32(a: int, b: int) -> None:
    """安全版は全 uint32 域で契約を満たす（Lean: midSafe_in_range）。"""
    lo, hi = sorted((a, b))
    assert contract_holds(mid_safe(lo, hi), lo, hi)


def test_naive_hidden_bug_at_scale() -> None:
    """Lean が全域を見て見つけた反例が、実装にも実在することを固定する。

    lo = hi = 2^31 で lo + hi = 2^32 がラップして 0 になり、mid = 0。
    契約 lo ≤ mid が破れる（現実的サイズのテストでは決して踏めない領域）。
    """
    lo = hi = 2**31
    assert mid_naive(lo, hi) == 0
    assert not contract_holds(mid_naive(lo, hi), lo, hi)
    # 同じ入力でも安全版は正しい
    assert contract_holds(mid_safe(lo, hi), lo, hi)
