# 例3: 端数配分・割り勘 — 静かにお金を溶かすバグを全域で塞ぐ

## この例が答える問い

> 例2（オーバーフロー）は発火点が一点でエッジケースすぎた。
> もっと**現実的な**、ふつうの業務コードで Lean の恩恵を実感したい。

`total` 円を `n` 人で配分する——請求・分割払い・按分で毎日書くコード。
素朴な `total // n` を全員に配ると余りが消え、**合計が合わない**。
これは実務で最も踏まれるバグの一つで、例2 のような「魔法の一点」ではなく
**割り切れない入力すべて**（大多数）で起きる。

## 題材: `allocate(total, n)`

満たすべき契約は2つ:

```
1. 保存: 取り分の合計 = total        （お金を生まない/消さない）
2. 公平: どの2人の取り分の差も ≤ 1    （偏った配分にしない）
```

| | 定義 |
|---|---|
| 素朴版 `naive_allocate` | 全員に `total // n` を配る → 余り `total % n` が**消える** |
| 正本 `allocate` | 基本額 `q = total // n` を配り、余り `r = total % n` を先頭 `r` 人に +1 |

素朴版は `1000 円 ÷ 3 人 = 333 × 3 = 999`。1 円が消える。

## テストと証明（実測値）

`demo_allocation.py`（10 万件のランダム配分, `total ≤ 10万`, `n ≤ 50`）:

| | 合計が合わなかった回数 | 消えた円の総額 |
|---|---|---|
| naive | 91,100 / 100,000 | 1,223,245 円 |
| allocate（正本準拠） | 0 | 0 円 |

素朴版は**大多数の入力**で破綻する。裏返すと、テストの入力選び次第で「割り切れるケース」ばかり
踏めば緑になりうる。正本準拠版は全入力で保存し、Lean がそれを**証明**でカバーする。

## Lean は全域を証明でカバーする（[`lean/Alloc.lean`](lean/Alloc.lean)）

```lean
-- 保存: 取り分の合計はちょうど total（あらゆる total, n）
theorem shares_sum (total n : Nat) (hn : 0 < n) : (shares total n).sum = total := by
  have hmod := Nat.div_add_mod total n
  have hlt := Nat.mod_lt total hn
  simp only [shares, dist_sum]; omega

-- 公平: 取り分はすべて q または q+1（⇒ どの2人も差 ≤ 1）
theorem dist_bounds (q r n : Nat) : ∀ x ∈ dist q r n, q ≤ x ∧ x ≤ q + 1 := ...

-- 素朴版は全域では保存しない。Lean は反例（1000 円 ÷ 3 人）を突きつける
theorem naive_loses_money : ¬ (∀ t n : Nat, 0 < n → (naive t n).sum = t) := by
  intro h; exact absurd (h 1000 3 (by decide)) (by decide)
```

`lake build` が通る = 保存・公平が Lean カーネルで**全入力について**検証された、ということ。

## 動かし方

前提: [`elan`](https://github.com/leanprover/elan)（Lean）と [`uv`](https://docs.astral.sh/uv/)。

```bash
# ① Lean: 保存・公平の全域証明と、素朴版の反例をカーネルで検査
cd examples/03_allocation/lean && lake build

# ② Python: 実装が性質を守ることを pytest で確認
cd ../../.. && uv run pytest -q examples/03_allocation/python/tests
#   test_conservation       … 合計 = total（Lean: shares_sum）
#   test_fairness           … max - min ≤ 1（Lean: dist_bounds）
#   test_naive_loses_money  … 素朴版が保存を破る反例が実在

# ③ 体験デモ: 素朴版が溶かした端数の総額を数で見せる
uv run python examples/03_allocation/python/demo_allocation.py
```

## ファイルの役割

| パス | 役割 |
|---|---|
| [`lean/Alloc.lean`](lean/Alloc.lean) | **正本**。配分の定義と、保存・公平の全域証明・素朴版の反証 |
| [`python/src/allocate.py`](python/src/allocate.py) | 実装。`allocate`（正本準拠）と教材用 `naive_allocate` |
| [`python/tests/test_allocate.py`](python/tests/test_allocate.py) | 保存・公平を hypothesis で、素朴版の反例を固定テストで |
| [`python/demo_allocation.py`](python/demo_allocation.py) | 素朴版が溶かした端数を数で見せるデモ |

## まとめ

例2（オーバーフロー）は「針の一点」だったが、この例のバグは**割り切れない入力すべて**で起きる、
ありふれた業務バグ。Lean は保存と公平を全入力について証明し、素朴版には反例を突きつける。
「テストは選んだ点、Lean は全域」という違いを、現実的な題材で体験できる。
