# 例4: 台帳の不変条件 — 「あらゆる操作列」を証明でしか保証できない

## この例が答える問い

> 例2 は「あらゆる値での保証」を、数値の一点（`2³¹`）で見せた。エッジケースすぎた。
> Lean の「全域保証」が**本当に割に合う**のはどんなときか？

答え: **広いのが数値範囲ではなく「操作の列」という無限空間**のとき。
2 口座間の送金で「総額は保存される（お金は移動するだけ）」という台帳の中核不変条件を考える。
テストは有限個の操作列しか試せない。Lean は**操作列への帰納法**で全ての列を一度に証明する。

これは Dijkstra の言葉そのもの——「テストはバグの**存在**は示せるが、**不在**は示せない」。

## 題材: 送金の 1 ステップと、その繰り返し

```
不変条件:  total(run s ops) = total s     （どんな操作列 ops でも総額不変）
```

| | 定義 |
|---|---|
| 正本 `step` | 送金額を残高でクランプ（`min amt 残高`）→ 引いた分だけ相手に足す |
| バグ版 `step_bad` | クランプ忘れ。借方は 0 止まり（`max(a-amt,0)`）、貸方は**満額**加算 |

バグ版は残高 5 の口座から 10 を送ると、`a: 5→0`（5 しか減らない）・`b: 0→10`（満額）で
**総額が 5 → 10 に増える**（無から 5 円が生まれる）。

## テストが示せるのは「存在」、証明が与えるのは「不在」

`demo_ledger.py` の出力:

```
① 手選びの正常系テスト（残高内だけの送金列）:
   bad 版でも総額保存 = True（緑になり、バグを見逃す）

② ランダム操作列 200000 件の総額保存違反:
   bad=192753（存在は見つかる）  ok=0（正しい版は一度も壊れない）
```

- **手で書く正常系テスト**（残高内だけの送金）は、バグ版でも緑になる（①=見逃し）。
- **ランダム/property test** はバグの**存在**を難なく見つける（②の bad）。property test は強力。
- しかし正しい実装が緑（②の ok=0）でも、それは**有限個の列を試しただけ**。
  「あらゆる操作列で保存」の**不在の保証**にはならない。

## Lean は全操作列を帰納法で証明する（[`lean/Ledger.lean`](lean/Ledger.lean)）

```lean
-- 1 ステップで総額保存（cases + omega）
theorem step_preserves (s : State) (op : Op) : total (step s op) = total s := by
  cases op <;> simp [step, total] <;> omega

-- 【肝】あらゆる操作列で総額保存（操作列への帰納法で一度に）
theorem run_preserves (s : State) (ops : List Op) : total (run s ops) = total s := by
  induction ops generalizing s with
  | nil => rfl
  | cons op rest ih => show total (run (step s op) rest) = total s
                       rw [ih (step s op), step_preserves]

-- バグ版は保存しない。Lean は反例（残高不足の送金）を突きつける
theorem runBad_not_conservative :
    ¬ (∀ (s : State) (ops : List Op), total (runBad s ops) = total s) := by
  intro h; exact absurd (h ⟨5, 0⟩ [Op.aToB 10]) (by decide)
```

`run_preserves` は `1` ステップの保存を、操作列という**無限空間**へ帰納法で持ち上げている。
テストでは原理的に到達できない保証で、ここに証明のコストが割に合う本質がある。

## 動かし方

前提: [`elan`](https://github.com/leanprover/elan)（Lean）と [`uv`](https://docs.astral.sh/uv/)。

```bash
# ① Lean: 全操作列での保存と、バグ版の反例をカーネルで検査
cd examples/04_ledger/lean && lake build

# ② Python: 実装の性質と、テストの見逃し/検出を pytest で確認
cd ../../.. && uv run pytest -q examples/04_ledger/python/tests
#   test_correct_preserves_total          … 正本準拠版は全ランダム列で保存
#   test_bad_looks_green_on_within_balance_ops … 手選び正常系ではバグ版も緑（見逃し）
#   test_bad_hidden_bug_from_lean_counterexample … Lean の反例が実装にも実在

# ③ 体験デモ: 「存在は見つかる／不在は証明でしか出せない」を数で対比
uv run python examples/04_ledger/python/demo_ledger.py
```

## ファイルの役割

| パス | 役割 |
|---|---|
| [`lean/Ledger.lean`](lean/Ledger.lean) | **正本**。送金の定義と、全操作列での保存証明・バグ版の反証 |
| [`python/src/ledger.py`](python/src/ledger.py) | 実装。`step`（正本準拠）と教材用 `step_bad`、`run`/`run_bad` |
| [`python/tests/test_ledger.py`](python/tests/test_ledger.py) | 性質・見逃し・反例の3系統を可視化 |
| [`python/demo_ledger.py`](python/demo_ledger.py) | 「存在 vs 不在」を数で対比するデモ |

## まとめ

例2 は「全域保証」を数値の一点で見せた。この例は同じ「全域保証」を、
**操作の列という無限空間**で語り直す。property test はバグの存在を見つけられるが、
正しい実装が「あらゆる操作列で不変条件を保つ」という**不在の保証**は、
Lean の帰納法による証明にしか出せない——これが証明のコストが最も割に合う場面。
