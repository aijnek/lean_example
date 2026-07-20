# 例5: 合成キーの往復・非衝突 — 前提の要否を証明と反例で確定する

## この例が答える問い

> Lean の恩恵を、もっと**軽くてありふれた**コードで見たい。

2 つの値 `(row, col)` を 1 つの ID にパックする `id = row * WIDTH + col`。
スプレッドシートのセル ID、タイルマップ、DB の複合キー、フラグのビット詰めなど、
実務で**毎日書く**コード。ここには暗黙の前提 `col < WIDTH` があり、
それを落とすと**別セルが同じ ID に化ける（衝突）**。Lean はこの前提の要否を、
往復・単射の全域証明と、前提を破ったときの反例で**明確に確定**する。

## 題材: `pack` / `unpack`（`W = 1000`）

満たすべき契約は2つ:

```
1. 往復:   col < W  ⇒  unpack(pack(r, c)) = (r, c)
2. 非衝突: col1,col2 < W かつ pack(r1,c1)=pack(r2,c2)  ⇒  (r1,c1)=(r2,c2)   （単射）
```

`col < W` を落とすと、`(row=0, col=W)` と `(row=1, col=0)` がどちらも `id = W` になり衝突する。

## テストと証明（実測値）

`demo_gridkey.py`（20 万件のランダムなセルで ID 衝突を数える）:

| | 衝突件数 |
|---|---|
| 正本準拠（`col < W`） | 0 |
| ガード無し（`col ≤ 2W`） | 56,170 |

前提を守れば衝突ゼロ、落とせば大量衝突。Lean は前者を**証明**、後者を**反例**で示す。

## Lean は往復・単射を全域で証明する（[`lean/GridKey.lean`](lean/GridKey.lean)）

```lean
-- 往復: col < W なら元の (r, c) に戻る（omega）
theorem roundtrip (r c : Nat) (hc : c < W) : unpack (pack r c) = (r, c) := by
  simp only [pack, unpack, W, Prod.mk.injEq] at *; omega

-- 非衝突（単射）: col < W の下では ID 一致 ⇒ セル一致（omega）
theorem pack_injective (r1 c1 r2 c2 : Nat) (h1 : c1 < W) (h2 : c2 < W)
    (h : pack r1 c1 = pack r2 c2) : r1 = r2 ∧ c1 = c2 := by
  simp only [pack, W] at *; omega

-- 前提を落とすと単射でない。Lean は反例 (0, W) と (1, 0) を突きつける
theorem collision_without_guard :
    ¬ (∀ r1 c1 r2 c2 : Nat, pack r1 c1 = pack r2 c2 → r1 = r2 ∧ c1 = c2) := by
  intro h; have : (0 : Nat) = 1 := (h 0 W 1 0 (by decide)).1
  exact absurd this (by decide)
```

いずれも `omega`/`decide` の一撃。軽量なのに、`col < W` という前提が
「あってもなくてもよい飾り」ではなく**正しさに必須**であることを全域で確定する。

## 動かし方

前提: [`elan`](https://github.com/leanprover/elan)（Lean）と [`uv`](https://docs.astral.sh/uv/)。

```bash
# ① Lean: 往復・単射の全域証明と、前提を破った反例をカーネルで検査
cd examples/05_gridkey/lean && lake build

# ② Python: 実装が性質を守ることを pytest で確認
cd ../../.. && uv run pytest -q examples/05_gridkey/python/tests
#   test_roundtrip                … col < W で往復成立（Lean: roundtrip）
#   test_injective                … col < W で単射（Lean: pack_injective）
#   test_collision_without_guard  … 前提を破ると衝突（Lean の反例が実在）

# ③ 体験デモ: ガード有無で ID 衝突件数を数で対比
uv run python examples/05_gridkey/python/demo_gridkey.py
```

## ファイルの役割

| パス | 役割 |
|---|---|
| [`lean/GridKey.lean`](lean/GridKey.lean) | **正本**。pack/unpack の定義と、往復・単射の全域証明・反例 |
| [`python/src/gridkey.py`](python/src/gridkey.py) | 実装。`pack` / `unpack`（正本準拠） |
| [`python/tests/test_gridkey.py`](python/tests/test_gridkey.py) | 往復・単射を hypothesis で、衝突の反例を固定テストで |
| [`python/demo_gridkey.py`](python/demo_gridkey.py) | ガード有無の衝突件数を数で見せるデモ |

## まとめ

`omega` 一撃で通る軽い例だが、実務価値は明確——「往復する」「衝突しない」という
シリアライズ/複合キーの基本契約と、それに必須の前提 `col < W` を、
Lean が**あらゆる (r, c)** について証明と反例で確定する。テストの点検では
「たまたま踏まなかった衝突」を保証にできない。
