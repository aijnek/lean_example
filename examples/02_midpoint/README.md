# 例2: テストが緑でも仕様は壊れている — Lean の本当のありがたみ

## この例が答える問い

> unit test は人間が決めた値で想定通りになることを確認するだけで仕様のバグがすり抜けうる。
> Lean は証明されれば**あらゆる値**で動作が保証される。——その違いを実感したい。

その理解は本質的に正しい。ここでは、**単体テストも property test（hypothesis）も緑になるのに、
仕様は全域では壊れている**という状況を、実在の有名バグで体験する。

- **テスト** = 人間が選んだ**有限個の入力点**での確認。
  Dijkstra の言葉どおり「テストはバグの**存在**は示せるが、**不在**は示せない」。
- **証明** = 全称量化（∀ = あらゆる値）をカーネルで検証。通れば全入力で成り立つ。

## 題材: 二分探索の中点 `mid = (lo + hi) / 2`

実在のバグ（Joshua Bloch, *"Nearly All Binary Searches and Mergesorts are Broken"*, 2006,
`java.util.Arrays.binarySearch`）。`lo + hi` が 32bit 整数の上限を超えて
**オーバーフロー**すると中点が壊れる。満たすべき契約はシンプル:

```
lo ≤ hi < 2^32  ⇒  lo ≤ mid ≤ hi
```

| | 定義 |
|---|---|
| 素朴版 `mid_naive` | `((lo + hi) % 2^32) // 2` — 加算がオーバーフローする |
| 安全版 `mid_safe`  | `lo + (hi - lo) // 2` — 差を取るので溢れない |

## テストと証明が食い違う（実測値）

`python demo_overflow.py` の出力（各200万件のランダム試行）:

| 入力域 | naive 契約違反 | safe 契約違反 |
|---|---|---|
| 現実的サイズ（配列長 〜100万 = `lo,hi ≤ 2^20`） | **0（緑！）** | 0 |
| 全 uint32 域（`lo,hi < 2^32`） | **約69%** | 0 |
| 反例 `lo = hi = 2^31` | `mid = 0 < lo`（違反） | 正しい |

**単体テストも hypothesis も「現実的な配列サイズ」しか踏まない**ので、素朴版のバグを一度も踏まずに緑になる。
`test_midpoint.py::test_both_green_on_realistic_sizes` が PASS することこそ、その落とし穴の再現。

## Lean は全域を証明でカバーする（[`lean/Midpoint.lean`](lean/Midpoint.lean)）

```lean
-- 安全版は「あらゆる」 lo ≤ hi < 2^32 で契約を満たす（全 2^32 通りを omega が一括証明）
theorem midSafe_in_range (lo hi : Nat) (hle : lo ≤ hi) (_hhi : hi < M) :
    lo ≤ midSafe lo hi ∧ midSafe lo hi ≤ hi := by
  unfold midSafe; omega

-- 素朴版は全域では契約を満たさない。Lean は反例（lo = hi = 2^31）を突きつける
theorem midNaive_not_correct :
    ¬ (∀ lo hi : Nat, lo ≤ hi → hi < M → lo ≤ midNaive lo hi) := by
  intro h
  exact absurd (h 2147483648 2147483648 (Nat.le_refl _) (by decide)) (by decide)
```

`lake build` が通る = これらが Lean カーネルで検証された、ということ。
`omega` は床除算 `/2` と切り詰め減算を扱え、`decide` はカーネルの高速 `Nat` 演算で
約40億の剰余・除算を即座に評価する。**人間が入力を選ぶ余地がない**のが証明の強み。

## 動かし方

前提: [`elan`](https://github.com/leanprover/elan)（Lean）と [`uv`](https://docs.astral.sh/uv/)。
リポジトリ直下（`examples/` の親）で:

```bash
# ① Lean: 全域の証明と反例をカーネルで検査
cd examples/02_midpoint/lean && lake build

# ② Python: テストと証明の食い違いを pytest で可視化
cd ../../.. && uv run pytest -q examples/02_midpoint/python/tests
#   test_both_green_on_realistic_sizes  … 現実サイズでは素朴版すら緑（バグを見逃す再現）
#   test_safe_holds_for_all_uint32      … 安全版は全域で契約成立
#   test_naive_hidden_bug_at_scale      … Lean が見つけた反例が実装にも実在

# ③ 体験デモ: 現実サイズ 0違反 → 全 uint32 域で naive 約69%違反
uv run python examples/02_midpoint/python/demo_overflow.py
```

## ファイルの役割

| パス | 役割 |
|---|---|
| [`lean/Midpoint.lean`](lean/Midpoint.lean) | **正本**。中点の定義と、契約の全域証明・素朴版の反証 |
| [`python/src/midpoint.py`](python/src/midpoint.py) | 実装。`mid_safe`（正本準拠）と教材用 `mid_naive` |
| [`python/tests/test_midpoint.py`](python/tests/test_midpoint.py) | テストと証明の食い違いを可視化する3本 |
| [`python/demo_overflow.py`](python/demo_overflow.py) | 入力範囲を変えて契約違反率を数で見せるデモ |

## まとめ

割引の例（[`../01_discount`](../01_discount)）は「Lean で**仕様の欠陥**（非単調）を暴く」話だった。
この例は「Lean は**あらゆる値での保証**を与えるが、テストは人間が選んだ点しか見ない」ことを、
テストが緑のまま見逃す実在バグで示している。両者が Lean の価値の二本柱:

1. 仕様そのものの整合性を証明できる（例1）
2. 全入力域での性質を、サンプリングではなく証明で保証できる（例2）
