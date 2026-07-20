/-
  Spec.lean — 段階割引の「正本（source of truth）」

  自然言語仕様（spec/01_natural_language.md）を Lean で一意に形式化する。
  ここに書かれた定義が「常に真」であり、可読ドキュメントとテストオラクルは
  ここから生成される。実装（Python）はこの定義に一致するよう書く。

  Lean 4 core のみ使用（mathlib 不要）。
-/

namespace DiscountSpec

/-! ## 1. 素朴な仕様（自然言語をそのまま実装した版） -/

/-- 割引率(%)。「以上」を `≥` で表し、高いしきい値を優先する。 -/
def naiveRate (amount : Nat) : Nat :=
  if amount ≥ 50000 then 15
  else if amount ≥ 30000 then 10
  else if amount ≥ 10000 then 5
  else 0

/-- 素朴な支払額：金額全体に単一の割引率を掛け、端数切り捨て。 -/
def naivePay (amount : Nat) : Nat :=
  amount - amount * naiveRate amount / 100

/-! ### 素朴版の性質を調べる（形式化して初めて分かること） -/

-- 支払額は元金以下（これは成り立つ）
theorem naivePay_le_amount (a : Nat) : naivePay a ≤ a :=
  Nat.sub_le _ _

-- 境界の確定：ちょうど 10000 円は 5% オフの対象（`≥` の帰結）
example : naiveRate 9999  = 0 := by decide
example : naiveRate 10000 = 5 := by decide

/--
  **重大な欠陥**：素朴版は単調ではない。
  29999 円の人より 30000 円の人の方が「支払いが少なくなる」逆転が起きる。
  自然言語仕様からは読み取れないが、Lean では反例が証明できる。

  naivePay 29999 = 28500,  naivePay 30000 = 27000
-/
theorem naive_is_not_monotone : naivePay 30000 < naivePay 29999 := by decide

/-! ## 2. 修正した仕様（本当に採用するルール） -/

/--
  累進割引（税の累進課税と同じ考え方）。
  金額を区間に分け、各区間に属する部分にだけその区間の割引を適用する。
    - [0, 10000)      : 0%  オフ（100% 支払う）
    - [10000, 30000)  : 5%  オフ（95% 支払う）
    - [30000, 50000)  : 10% オフ（90% 支払う）
    - [50000, ∞)      : 15% オフ（85% 支払う）
  各区間の支払額を整数で床関数して合計する。構成上、単調性が保証される。
-/
def pay (amount : Nat) : Nat :=
  min amount 10000                       -- [0,10000)      を 100%
    + min (amount - 10000) 20000 * 95 / 100 -- [10000,30000) を 95%
    + min (amount - 30000) 20000 * 90 / 100 -- [30000,50000) を 90%
    + (amount - 50000) * 85 / 100           -- [50000,∞)     を 85%

/-! ### 修正版が満たすべき性質（Python 実装が守るべき契約） -/

/-- 性質1：支払額は元金以下。 -/
theorem pay_le_amount (a : Nat) : pay a ≤ a := by
  unfold pay
  omega

/-- 性質2：単調性。金額が増えれば支払額も減らない（逆転が起きない）。 -/
theorem pay_monotone {a b : Nat} (h : a ≤ b) : pay a ≤ pay b := by
  unfold pay
  omega

/-- 性質3：素朴版で壊れていた境界も、修正版では単調。 -/
theorem pay_fixes_boundary : pay 29999 ≤ pay 30000 := by decide

-- 境界の具体値（テストオラクル・ドキュメントと突き合わせる基準）
example : pay 9999  = 9999  := by decide
example : pay 10000 = 10000 := by decide
example : pay 30000 = 29000 := by decide
example : pay 50000 = 47000 := by decide

end DiscountSpec
