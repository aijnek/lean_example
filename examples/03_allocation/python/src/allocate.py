"""端数配分（割り勘・按分）の Python 実装（例3）。

正本は `lean/Alloc.lean`。この実装は Lean で証明した2つの契約
  1. 保存: 取り分の合計 = total（お金を生まない/消さない）
  2. 公平: どの2人の取り分の差も ≤ 1
を満たすように書かれている。

正本と同じく「基本額 q = total // n を全員に配り、余り r = total % n を
先頭 r 人に +1 する」方式。素朴版 naive_allocate は余りを捨てるので合計が合わない。
"""


def allocate(total: int, n: int) -> list[int]:
    """total を n 人に配分する（正本 `Alloc.shares` に一致）。

    先頭 r = total % n 人が q+1、残りが q（q = total // n）を受け取る。
    合計は必ず total、取り分の差は高々 1。
    """
    if n <= 0:
        raise ValueError("n must be positive")
    q, r = divmod(total, n)
    return [q + 1 if i < r else q for i in range(n)]


def naive_allocate(total: int, n: int) -> list[int]:
    """素朴版（欠陥あり・教材用）。全員に total // n を配る。

    余り total % n が捨てられるため合計が total に届かない。
    Lean `Alloc.naive_loses_money` で「常に保存する」が反証された版。
    """
    if n <= 0:
        raise ValueError("n must be positive")
    return [total // n] * n
