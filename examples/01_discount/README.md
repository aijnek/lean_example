# 仕様駆動開発を手で動かす: 自然言語 → Lean → Python

「正本（source of truth）を自然言語ではなく **Lean で形式的に書き**、そこから
**可読ドキュメント**と**テストオラクル**を生成し、実装（Python）はそれをパスするように書く」
という流れを、最小の実例で体験するためのリポジトリ。

題材は **段階割引の計算**。しきい値と境界を持つ「よくあるビジネスルール」で、
自然言語仕様が曖昧になりやすく、形式化の価値がはっきり出る。

---

## 全体像

```
 spec/01_natural_language.md   ← ① 出発点：曖昧な自然言語仕様
            │  形式化（人が翻訳）
            ▼
 lean/Spec.lean                ← ② 正本：一意な定義 ＋ 性質を定理で証明
            │
     ┌──────┴───────────────┐  （Lean から生成）
     ▼                      ▼
 oracle/golden.json     docs/spec_generated.md
 ③ テストオラクル        ④ 可読ドキュメント
     │                      
     ▼  （これに一致するよう実装）
 python/src/discount.py        ← ⑤ 実装
            │
            ▼
 python/tests/*                ← ⑥ golden 突き合わせ＋性質テストで検証
```

Lean は Python を直接テストするわけではない。Lean の役割は
**「期待値の出どころ（オラクル）」と「性質の保証（証明）」を提供する上流**であること。

---

## この例のハイライト：Lean が仕様の欠陥を暴く

自然言語仕様「1万で5%、3万で10%、5万で15%オフ」を素直に実装すると、
**金額が増えたのに支払いが減る逆転**が起きる。Lean ではこれを反例として証明できる:

```lean
-- lean/Spec.lean
theorem naive_is_not_monotone : naivePay 30000 < naivePay 29999 := by decide
--   naivePay 29999 = 28500 円,  naivePay 30000 = 27000 円（30000円払う方が安い！）
```

自然言語仕様のままでは気づけない。そこで**累進割引**（税の累進課税と同じ）に仕様を
定義し直し、単調性を **定理として証明**した上で正本とする:

```lean
theorem pay_le_amount (a : Nat) : pay a ≤ a := by unfold pay; omega          -- 支払額は元金以下
theorem pay_monotone {a b : Nat} (h : a ≤ b) : pay a ≤ pay b := by unfold pay; omega  -- 単調
```

証明が通る = 「仕様自体が意図した性質を満たす」保証。これは自然言語仕様には出せない。

---

## 動かし方

前提: [`elan`](https://github.com/leanprover/elan)（Lean 導入済み）と [`uv`](https://docs.astral.sh/uv/)。
以下はこの例のフォルダ（`examples/01_discount/`）を起点とする。

### 1. Lean 側：証明を検査し、オラクルとドキュメントを生成

```bash
cd lean
lake build                                  # ← ここで全証明がチェックされる（通れば仕様は正しい）
lake exe gen_oracle > ../oracle/golden.json # ③ テストオラクル生成
lake exe gen_docs   > ../docs/spec_generated.md # ④ 可読ドキュメント生成
cd ..
```

`lake build` が成功する＝ `Spec.lean` の全定理（境界値・上限・単調性・素朴版の反例）が
Lean カーネルで検証された、ということ。

### 2. Python 側：実装をオラクルと性質で検証

```bash
# uv はリポジトリ直下の pyproject.toml を自動で見つける（cwd はどこでも可）
uv sync                        # 依存（pytest, hypothesis）を用意
uv run pytest -q python/tests  # ⑥ golden 突き合わせ + 性質テスト（この例だけ）
```

### 3. 「欠陥→修正」の体験

```bash
uv run python python/demo_bug.py
# [naive_pay（素朴・欠陥）] 7/54 一致 — 例: amount=10000 …
# [pay（累進・正本準拠）]   54/54 一致 — 全件一致 ✓
```

素朴実装は正本オラクルに落ち、正本準拠の実装は全件一致する。

---

## ファイルの役割

| パス | 役割 |
|---|---|
| [`spec/01_natural_language.md`](spec/01_natural_language.md) | ①出発点の自然言語仕様と、その曖昧さの列挙 |
| [`lean/Spec.lean`](lean/Spec.lean) | ②**正本**。割引の定義と、満たすべき性質の定理・証明 |
| [`lean/GenOracle.lean`](lean/GenOracle.lean) | 正本から③ `golden.json` を出力する生成器 |
| [`lean/GenDocs.lean`](lean/GenDocs.lean) | 正本から④ Markdown 仕様書を出力する生成器 |
| [`oracle/golden.json`](oracle/golden.json) | ③生成物：入力→期待支払額（テストオラクル） |
| [`docs/spec_generated.md`](docs/spec_generated.md) | ④生成物：可読ドキュメント（手編集禁止） |
| [`python/src/discount.py`](python/src/discount.py) | ⑤実装。正本に一致する `pay`（と教材用 `naive_pay`） |
| [`python/tests/test_golden.py`](python/tests/test_golden.py) | ⑥ golden.json との全件突き合わせ |
| [`python/tests/test_props.py`](python/tests/test_props.py) | ⑥ Lean で証明した性質を hypothesis で検証 |

---

## Lean をまだ知らない人向けメモ

- **Lean** は定理証明支援系（かつ関数型プログラミング言語）。`def` で関数を定義し、
  `theorem ... := by ...` で「その関数が満たす性質」を機械チェック可能な形で証明する。
- `by decide` は「有限的に計算して真偽を判定」するタクティク。境界値や具体的な反例に使う。
- `by omega` は線形算術（`+ - * (定数倍) / (定数) min max`）を自動で証明するタクティク。
  ここでは単調性や上限の証明に使っている。
- `Nat` は 0 以上の整数。引き算は 0 で頭打ち（`3 - 5 = 0`）。Python では `max(x-y, 0)` で再現している。
- 正本を変えたら `lake build` で証明が壊れていないか確認し、生成物（oracle/docs）を作り直す。
  これが「正本＝Lean、ドキュメントとテストは常に生成物」という仕様駆動のサイクル。
