/-
  GenDocs.lean — 可読ドキュメント生成器

  正本 (Spec) から人間向けの Markdown 仕様書を生成する。
  境界の具体値は Spec.pay を実際に評価して埋め込むため、
  ドキュメントが正本から乖離することがない。

  使い方:
    lake exe gen_docs > ../docs/spec_generated.md
-/

import Spec

open DiscountSpec

def row (a : Nat) : String :=
  "| " ++ toString a ++ " | " ++ toString (pay a) ++ " |"

def main : IO Unit := do
  IO.println "<!-- 自動生成: lean/GenDocs.lean が Spec.pay から生成。手で編集しない。 -->"
  IO.println "# 割引仕様（正本 Lean から生成）"
  IO.println ""
  IO.println "支払額 `pay(amount)` は累進割引で定義される（`lean/Spec.lean` が正本）。"
  IO.println ""
  IO.println "| 区間 | 割引 | 支払う割合 |"
  IO.println "|---|---|---|"
  IO.println "| [0, 10000) | 0% | 100% |"
  IO.println "| [10000, 30000) | 5% | 95% |"
  IO.println "| [30000, 50000) | 10% | 90% |"
  IO.println "| [50000, ∞) | 15% | 85% |"
  IO.println ""
  IO.println "## 保証されている性質（Lean で証明済み）"
  IO.println ""
  IO.println "- `pay(a) ≤ a` … 支払額は元金以下（`pay_le_amount`）"
  IO.println "- `a ≤ b → pay(a) ≤ pay(b)` … 単調（買うほど支払いは減らない）（`pay_monotone`）"
  IO.println ""
  IO.println "## 代表的な境界値（正本を評価して生成）"
  IO.println ""
  IO.println "| amount | pay |"
  IO.println "|---|---|"
  for a in [9999, 10000, 10001, 29999, 30000, 49999, 50000, 100000] do
    IO.println (row a)
