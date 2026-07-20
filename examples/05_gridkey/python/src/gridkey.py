"""合成キー（2 値 → 1 ID）のパック/アンパック（例5）。

正本は `lean/GridKey.lean`。契約は2つ:
  1. 往復: col < W なら unpack(pack(r, c)) == (r, c)
  2. 非衝突（単射）: col < W の下では別セルが同じ ID に化けない

スプレッドシートのセル ID、タイルマップ、DB の複合キーなどで頻出のコード。
`col < W` の前提を落とすと衝突（別セルが同じ ID）が起きる。
"""

W = 1000  # 1 行あたりの列数（グリッドの幅）


def pack(r: int, c: int) -> int:
    """(row, col) を 1 つの ID にパックする（正本 `GridKey.pack` に一致）。"""
    return r * W + c


def unpack(id: int) -> tuple[int, int]:
    """ID を (row, col) に戻す（正本 `GridKey.unpack` に一致）。"""
    return (id // W, id % W)
