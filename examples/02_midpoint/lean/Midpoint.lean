/-
  Midpoint.lean — 例2 の「正本（source of truth）」

  題材: 二分探索の中点 `mid = (lo + hi) / 2`。
  これは実在の有名バグ（Joshua Bloch, 2006,
  java.util.Arrays.binarySearch）で、lo + hi が整数の上限を超えて
  オーバーフローすると mid が壊れる。

  この例のねらい:
    「あらゆる値で成り立つ」を Lean は全域で証明できるのに対し、
    単体テストや property test（hypothesis）は人間が選んだ現実的な
    入力範囲しか踏まないため、このバグを一度も踏まずに緑になってしまう。

  Lean 4 core のみ使用（mathlib 不要）。
  32bit 符号なし整数を Nat で模擬する:
    - 上限で折り返す加算 → `(lo + hi) % M`
    - 端数切り捨ての半分 → `/ 2`（Nat の整数除算は床関数）
-/

namespace Midpoint

/-- 32bit 符号なし整数の上限（2^32）。 -/
def M : Nat := 4294967296

/--
  素朴版の中点。C/Java の `int`/`uint32` と同じく、`lo + hi` が
  2^32 を超えるとラップアラウンド（`% M`）してから半分にする。
-/
def midNaive (lo hi : Nat) : Nat := (lo + hi) % M / 2

/--
  安全版の中点。先に差を取ってから半分にするので、途中計算が
  `hi` を超えず、32bit の範囲で決してオーバーフローしない。
-/
def midSafe (lo hi : Nat) : Nat := lo + (hi - lo) / 2

/-! ### 満たすべき契約と、その検証 -/

/--
  性質（契約）: 安全版は「あらゆる」`lo ≤ hi < 2^32` について
  `lo ≤ mid ≤ hi` を満たす。全 2^32 通りを omega が一括で証明する
  （human が選んだ有限個の入力ではなく、全域の保証）。
-/
theorem midSafe_in_range (lo hi : Nat) (hle : lo ≤ hi) (_hhi : hi < M) :
    lo ≤ midSafe lo hi ∧ midSafe lo hi ≤ hi := by
  unfold midSafe
  omega

/--
  ついでに「安全版はオーバーフローしない」も全域で保証される
  （結果は hi 以下、ゆえに 2^32 未満）。
-/
theorem midSafe_no_overflow (lo hi : Nat) (hle : lo ≤ hi) (hhi : hi < M) :
    midSafe lo hi < M := by
  unfold midSafe
  omega

/-! ### 素朴版の反例（Lean が全域を見て見つける「針」） -/

-- lo = hi = 2^31 のとき、lo + hi = 2^32 がラップして 0 になり、mid = 0。
example : midNaive 2147483648 2147483648 = 0 := by decide

-- その mid は lo（= 2^31）を下回る。契約 `lo ≤ mid` が破れている。
example : ¬ (2147483648 ≤ midNaive 2147483648 2147483648) := by decide

/--
  ゆえに「素朴版が全域で契約を満たす」という主張は**偽**である。
  現実的サイズのテストは緑でも、この定理は証明できない
  （＝ Lean は反例の存在を突きつける）。
-/
theorem midNaive_not_correct :
    ¬ (∀ lo hi : Nat, lo ≤ hi → hi < M → lo ≤ midNaive lo hi) := by
  intro h
  exact absurd (h 2147483648 2147483648 (Nat.le_refl _) (by decide)) (by decide)

end Midpoint
