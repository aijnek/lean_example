"""割引計算の Python 実装。

正本は `lean/Spec.lean`。この実装は
  - Lean が生成した `oracle/golden.json`（テストオラクル）
  - Lean で証明した性質（`python/tests/test_props.py`）
の両方を満たすように書かれている。

注意: Lean の `Nat` の引き算は 0 で頭打ち（truncated subtraction）になるため、
Python では `max(x - y, 0)` で同じ意味を再現している。
"""


def naive_rate(amount: int) -> int:
    """自然言語仕様の「1万で5%、3万で10%、5万で15%」を素直に表した割引率。"""
    if amount >= 50000:
        return 15
    elif amount >= 30000:
        return 10
    elif amount >= 10000:
        return 5
    else:
        return 0


def naive_pay(amount: int) -> int:
    """素朴版（欠陥あり・教材用）。

    金額全体に単一の割引率を掛ける。Lean で「非単調」と証明された版で、
    29999 円より 30000 円の方が支払いが少なくなる逆転が起きる。
    実運用には使わない。`demo_bug.py` で golden に対して落ちることを確認できる。
    """
    return amount - amount * naive_rate(amount) // 100


def pay(amount: int) -> int:
    """正本 `DiscountSpec.pay` に一致する累進割引の支払額。

    金額を区間に分け、各区間の部分にだけその区間の割引率を適用する。
      [0,10000):100%  [10000,30000):95%  [30000,50000):90%  [50000,∞):85%
    """
    b0 = min(amount, 10000)
    b1 = min(max(amount - 10000, 0), 20000) * 95 // 100
    b2 = min(max(amount - 30000, 0), 20000) * 90 // 100
    b3 = max(amount - 50000, 0) * 85 // 100
    return b0 + b1 + b2 + b3
