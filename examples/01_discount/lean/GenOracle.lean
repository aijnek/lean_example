/-
  GenOracle.lean — テストオラクル生成器

  正本 (Spec.pay) を使って「入力 → 期待出力」の対応表を JSON で出力する。
  この JSON が Python 実装の突き合わせ基準（ゴールデンベクタ）になる。
  期待値の出どころは人間ではなく、証明済みの Lean 仕様である点が肝。

  使い方（oracle/golden.json に書き出す）:
    lake exe gen_oracle > ../oracle/golden.json
-/

import Spec

open DiscountSpec

/-- 境界とその前後、および一定間隔のグリッド。 -/
def grid : List Nat :=
  let boundaries := [0, 1, 9999, 10000, 10001,
                     29999, 30000, 30001,
                     49999, 50000, 50001,
                     99999, 100000]
  let steps := (List.range 41).map (· * 2500)  -- 0,2500,…,100000
  boundaries ++ steps

/-- 1 件分の JSON オブジェクト（正本 pay で期待値を計算）。 -/
def entry (a : Nat) : String :=
  "  {\"amount\": " ++ toString a ++ ", \"pay\": " ++ toString (pay a) ++ "}"

def main : IO Unit := do
  let items := grid.map entry
  IO.println "["
  IO.println (String.intercalate ",\n" items)
  IO.println "]"
