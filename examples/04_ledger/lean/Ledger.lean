/-
  Ledger.lean — 例4 の「正本（source of truth）」

  題材: 2 口座間の送金。台帳の中核不変条件「総額は保存される
  （お金は口座間を移動するだけで、増えも減りもしない）」を、
  **あらゆる操作列**について帰納法で証明する。

  この例のねらい:
    例2 の「全域保証」を、数値の一点ではなく **操作の列という無限空間** で語り直す。
    テストは有限個の操作列しか試せない（組み合わせ爆発）ため、
    残高不足の送金でお金が増えるバグを、手選びの正常系テストは緑のまま見逃す。
    Lean は操作列への帰納法で「どんな列でも保存」を一度に証明する。

  Lean 4 core のみ使用（mathlib 不要）。
-/

namespace Ledger

/-- 2 口座の残高。 -/
structure State where
  a : Nat
  b : Nat
deriving DecidableEq

/-- 台帳の総額。これが保存されるべき不変量。 -/
def total (s : State) : Nat := s.a + s.b

/-- 送金操作: a→b または b→a に amt を送る。 -/
inductive Op where
  | aToB (amt : Nat)
  | bToA (amt : Nat)

/--
  正しい 1 ステップ。送金額は残高でクランプする（`min amt 残高`）ので、
  引いた分だけ相手に足され、総額は必ず保存される。
-/
def step (s : State) : Op → State
  | .aToB amt => let m := min amt s.a; ⟨s.a - m, s.b + m⟩
  | .bToA amt => let m := min amt s.b; ⟨s.a + m, s.b - m⟩

/-- 操作列を順に適用する。 -/
def run (s : State) (ops : List Op) : State := ops.foldl step s

/-! ### 不変条件の全域証明 -/

/-- 1 ステップで総額は保存される（cases + omega）。 -/
theorem step_preserves (s : State) (op : Op) : total (step s op) = total s := by
  cases op <;> simp [step, total] <;> omega

/--
  【肝】**あらゆる操作列**で総額は保存される。操作列への帰納法で一度に証明する。
  テストのように有限個の列を試すのではなく、無限の列すべてをカバーする。
-/
theorem run_preserves (s : State) (ops : List Op) : total (run s ops) = total s := by
  induction ops generalizing s with
  | nil => rfl
  | cons op rest ih =>
    show total (run (step s op) rest) = total s
    rw [ih (step s op), step_preserves]

/-! ### バグ版の反証（残高クランプを忘れるとお金が増える） -/

/--
  バグ版の 1 ステップ。送金額を残高でクランプしない。
  借方は Nat の切り詰め減算で 0 止まり、貸方には満額が足されるため、
  残高不足の送金で総額が**増えてしまう**。
-/
def stepBad (s : State) : Op → State
  | .aToB amt => ⟨s.a - amt, s.b + amt⟩
  | .bToA amt => ⟨s.a + amt, s.b - amt⟩

def runBad (s : State) (ops : List Op) : State := ops.foldl stepBad s

-- a=5 の口座から 10 を送ると、借方は 0 止まり(5 しか減らない)・貸方は満額 +10 で、
-- 総額が 5 → 10 に増える（差額 5 円が無から生まれる）。
example : total (runBad ⟨5, 0⟩ [Op.aToB 10]) = 10 := by decide

/--
  ゆえに「バグ版は総額を保存する」という主張は**偽**。
  残高内だけの送金を並べた手選びテストは緑でも、この定理は証明できない。
-/
theorem runBad_not_conservative :
    ¬ (∀ (s : State) (ops : List Op), total (runBad s ops) = total s) := by
  intro h
  exact absurd (h ⟨5, 0⟩ [Op.aToB 10]) (by decide)

end Ledger
