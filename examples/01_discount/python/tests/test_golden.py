"""ゴールデンベクタ突き合わせ。

Lean（正本）が生成した oracle/golden.json の全ケースについて、
Python 実装 pay() の出力が期待値と一致することを検証する。
期待値の出どころは人間ではなく Lean である点が肝。
"""

import json
import pathlib

import pytest

from discount import pay

ROOT = pathlib.Path(__file__).resolve().parents[2]
GOLDEN = json.loads((ROOT / "oracle" / "golden.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", GOLDEN, ids=lambda c: str(c["amount"]))
def test_pay_matches_oracle(case: dict) -> None:
    assert pay(case["amount"]) == case["pay"]
