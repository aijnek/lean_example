"""二分探索の中点計算（例2 の Python 実装）。

正本は `lean/Midpoint.lean`。この実装は Lean で証明した契約
  lo ≤ hi < 2^32  ⇒  lo ≤ mid ≤ hi
を満たすように書かれている。

題材は実在の有名バグ（Joshua Bloch, "Nearly All Binary Searches and
Mergesorts are Broken", 2006, java.util.Arrays.binarySearch）。
`lo + hi` が 32bit 整数の上限を超えるとオーバーフローし、中点が壊れる。

注意: Lean の `Nat` の整数除算は床関数、加算のラップは `% M` で表現した。
Python では `//`（床除算）と `% M` で同じ意味を再現している。
"""

M = 2**32  # 32bit 符号なし整数の上限


def mid_naive(lo: int, hi: int) -> int:
    """素朴版（欠陥あり・教材用）。

    C/Java の int/uint32 と同じく、lo + hi が 2^32 を超えると
    ラップアラウンドしてから半分にする。Lean で「全域では契約を
    満たさない」と反証された版。lo = hi = 2^31 で mid = 0 になり、
    契約 lo ≤ mid が破れる。
    """
    return ((lo + hi) % M) // 2


def mid_safe(lo: int, hi: int) -> int:
    """安全版。差を取ってから半分にするのでオーバーフローしない。

    正本 `Midpoint.midSafe` に一致。Lean の `midSafe_in_range` で
    「あらゆる」lo ≤ hi < 2^32 について lo ≤ mid ≤ hi が証明済み。
    """
    return lo + (hi - lo) // 2
