/-
  GridKey.lean — 例5 の「正本（source of truth）」

  題材: 2 つの値 (row, col) を 1 つの整数 ID にパックする
    id = row * WIDTH + col
  スプレッドシートのセル ID、タイルマップ、DB の複合キーなど、
  実務で極めて頻出のコード。

  この例のねらい:
    「往復が元に戻る（round-trip）」と「別セルが同じ ID に化けない（非衝突=単射）」を
    全域で保証する。前提 `col < WIDTH` を落とすと衝突が起きることを Lean が突きつける。
    往復・単射はいずれも `omega` 一撃で閉じる、軽量な全域保証の例。

  Lean 4 core のみ使用（mathlib 不要）。
-/

namespace GridKey

/-- 1 行あたりの列数（グリッドの幅）。 -/
def W : Nat := 1000

/-- (row, col) を 1 つの ID にパックする。 -/
def pack (r c : Nat) : Nat := r * W + c

/-- ID を (row, col) に戻す。 -/
def unpack (id : Nat) : Nat × Nat := (id / W, id % W)

/-! ### 全域での保証 -/

/-- 往復: `col < W` なら pack→unpack で元の (r, c) に戻る（omega）。 -/
theorem roundtrip (r c : Nat) (hc : c < W) : unpack (pack r c) = (r, c) := by
  simp only [pack, unpack, W, Prod.mk.injEq] at *
  omega

/--
  非衝突（単射）: `col < W` の下では、ID が一致するのは (row, col) が一致するときだけ。
  ＝別々のセルが同じ ID に化けることはない。
-/
theorem pack_injective (r1 c1 r2 c2 : Nat) (h1 : c1 < W) (h2 : c2 < W)
    (h : pack r1 c1 = pack r2 c2) : r1 = r2 ∧ c1 = c2 := by
  simp only [pack, W] at *
  omega

/-! ### 前提を落とすと衝突する（Lean が突きつける反例） -/

-- (0, W) と (1, 0) は別セルなのに同じ ID になる（col < W を破った場合）。
example : pack 0 W = pack 1 0 := by decide

/--
  ゆえに「col の範囲を問わず pack は単射」という主張は**偽**。
  `col < W` を保証しない実装は、別セルを同じ ID に潰す（衝突）。
-/
theorem collision_without_guard :
    ¬ (∀ r1 c1 r2 c2 : Nat, pack r1 c1 = pack r2 c2 → r1 = r2 ∧ c1 = c2) := by
  intro h
  have : (0 : Nat) = 1 := (h 0 W 1 0 (by decide)).1
  exact absurd this (by decide)

end GridKey
