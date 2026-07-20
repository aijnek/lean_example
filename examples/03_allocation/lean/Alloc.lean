/-
  Alloc.lean — 例3 の「正本（source of truth）」

  題材: total 円を n 人で配分する（割り勘・按分）。
  「合計が合わない／不公平」は会計・分割払いで最も踏まれるバグの一つ。

  この例のねらい:
    素朴な `total / n` を全員に配ると `total % n` 円が消える（1000円÷3人=333×3=999）。
    正本は「先頭 r 人に基本額 q を +1 する」配分とし、次の2つを全域で証明する:
      1. 保存: 取り分の合計 = total（お金を生まない/消さない）
      2. 公平: どの2人の取り分の差も ≤ 1

  Lean 4 core のみ使用（mathlib 不要）。
-/

namespace Alloc

/--
  q を基本額、先頭 r 人に +1 を乗せた、長さ n の取り分リスト。
  例: dist 333 1 3 = [334, 333, 333]
-/
def dist (q : Nat) : (r n : Nat) → List Nat
  | _,   0   => []
  | 0,   n+1 => q     :: dist q 0 n
  | r+1, n+1 => (q+1) :: dist q r n

/-- total を n 人に配分した取り分リスト（正本）。 -/
def shares (total n : Nat) : List Nat := dist (total / n) (total % n) n

/-! ### 満たすべき性質と、その全域証明 -/

/-- 補題: dist の総和は `n * q + min r n`（n への帰納 + omega）。 -/
theorem dist_sum (q r n : Nat) : (dist q r n).sum = n * q + min r n := by
  induction n generalizing r with
  | zero => simp [dist]
  | succ n ih => cases r <;> simp [dist, ih, Nat.succ_mul] <;> omega

/--
  性質1（保存）: 取り分の合計はちょうど total。
  `total % n < n` なので `min r n = r`、`n * (total/n) + total%n = total`（Nat.div_add_mod）。
-/
theorem shares_sum (total n : Nat) (hn : 0 < n) : (shares total n).sum = total := by
  have hmod := Nat.div_add_mod total n
  have hlt := Nat.mod_lt total hn
  simp only [shares, dist_sum]
  omega

/--
  性質2（公平）: 取り分はすべて q または q+1（＝どの2人も差 ≤ 1）。
-/
theorem dist_bounds (q r n : Nat) : ∀ x ∈ dist q r n, q ≤ x ∧ x ≤ q + 1 := by
  induction n generalizing r with
  | zero => simp [dist]
  | succ n ih =>
    cases r with
    | zero =>
      intro x hx; simp [dist, List.mem_cons] at hx
      rcases hx with h | h
      · omega
      · exact ih 0 x h
    | succ r =>
      intro x hx; simp [dist, List.mem_cons] at hx
      rcases hx with h | h
      · omega
      · exact ih r x h

/-! ### 素朴版の反証（Lean が全域を見て突きつける欠陥） -/

/-- 素朴版: 全員に `total / n` を配る。余り `total % n` が消える。 -/
def naive (total n : Nat) : List Nat := List.replicate n (total / n)

-- 1000 円を 3 人に素朴配分すると合計 999 円（1 円が消える）。
example : (naive 1000 3).sum = 999 := by decide

/--
  ゆえに「素朴版は常に合計を保存する」という主張は**偽**。
  現実的なテストが特定の (total, n) で緑でも、この定理は証明できない。
-/
theorem naive_loses_money : ¬ (∀ t n : Nat, 0 < n → (naive t n).sum = t) := by
  intro h
  exact absurd (h 1000 3 (by decide)) (by decide)

end Alloc
