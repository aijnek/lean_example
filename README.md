# Lean を「正本」にする — 仕様駆動と証明の網羅性を体験する例集

「テストは人間が選んだ有限個の値を確認するだけ。Lean で証明すれば**あらゆる値**で保証される」——
この違いを、手を動かして実感するための最小サンプル集。

## テスト vs 証明（この例集のテーマ）

- **単体テスト / property test** = 人間（や乱数）が選んだ**有限個の入力点**での確認。
  仕様自体の欠陥や、誰も踏まなかった入力点のバグはすり抜ける。
  Dijkstra:「テストはバグの**存在**は示せるが、**不在**は示せない」。
- **Lean の証明** = 全称量化（∀ = あらゆる値）を Lean カーネルで検証。
  通れば全入力で性質が成り立つことが保証される。人間が入力を選ぶ余地がない。

Lean の価値は二本柱。各例がそれぞれを担当する。

## 例一覧

| 例 | 題材 | 何を実感するか |
|---|---|---|
| [`examples/01_discount`](examples/01_discount) | 段階割引の計算 | Lean は**仕様そのものの欠陥**を暴く（自然言語仕様を素直に実装すると「金額が増えたのに支払いが減る」逆転。Lean は反例を証明し、累進割引に定義し直して単調性を定理として保証）。自然言語 → Lean 正本 → 生成ドキュメント / テストオラクル → Python 実装、という**仕様駆動**の流れも体験できる。 |
| [`examples/02_midpoint`](examples/02_midpoint) | 二分探索の中点 `(lo+hi)/2` | Lean は**あらゆる値での保証**を与える。単体テストも hypothesis も「現実的な配列サイズ」しか踏まず、実在の有名オーバーフローバグ（Bloch 2006）を**緑のまま見逃す**。Lean は全 2^32 通りを証明でカバーし、反例を突きつける。※発火点が一点でやや極端なエッジケース。**より現実的な恩恵は 03–05 を参照**。 |
| [`examples/03_allocation`](examples/03_allocation) | 端数配分・割り勘 | **消える端数**。素朴な `total // n` は余りを溶かし合計が合わない（会計・分割払いの頻出バグ、割り切れない入力すべてで発生）。Lean は「合計 = total（保存）」と「取り分の差 ≤ 1（公平）」を全入力で証明。 |
| [`examples/04_ledger`](examples/04_ledger) | 台帳の送金（総額保存） | **全域保証を“操作の列”で語り直す**。テストは有限個の操作列しか試せない。Lean は**操作列への帰納法**で「あらゆる送金列で総額保存」を一度に証明——Dijkstra「テストは存在は示せても不在は示せない」の実演。 |
| [`examples/05_gridkey`](examples/05_gridkey) | 合成キー `row*W+col` | **前提の要否を確定する**。セル ID / 複合キーの往復・非衝突（単射）を全域証明し、前提 `col < W` を落とすと衝突する反例を突きつける。`omega` 一撃の軽量例。 |

## 動かし方

前提: [`elan`](https://github.com/leanprover/elan)（Lean）と [`uv`](https://docs.astral.sh/uv/)。
Python は 2 例で単一の venv・`uv.lock` を共有する（モジュール名は衝突しない）。

```bash
uv sync              # 依存（pytest, hypothesis）を用意
uv run pytest -q     # 両例のテストをまとめて実行

# 各例の Lean 証明を検査（詳細は各 README 参照）
cd examples/01_discount/lean  && lake build && cd ../../..
cd examples/02_midpoint/lean  && lake build && cd ../../..
cd examples/03_allocation/lean && lake build && cd ../../..
cd examples/04_ledger/lean    && lake build && cd ../../..
cd examples/05_gridkey/lean   && lake build && cd ../../..
```

各例の詳しい流れ・コード解説・体験デモは、それぞれの README を参照:

- [`examples/01_discount/README.md`](examples/01_discount/README.md)
- [`examples/02_midpoint/README.md`](examples/02_midpoint/README.md)
- [`examples/03_allocation/README.md`](examples/03_allocation/README.md)
- [`examples/04_ledger/README.md`](examples/04_ledger/README.md)
- [`examples/05_gridkey/README.md`](examples/05_gridkey/README.md)

## Lean をまだ知らない人向けメモ

- **Lean** は定理証明支援系（かつ関数型プログラミング言語）。`def` で関数を定義し、
  `theorem ... := by ...` で「その関数が満たす性質」を機械チェック可能な形で証明する。
- `by decide` は「有限的に計算して真偽を判定」するタクティク。境界値や具体的な反例に使う。
- `by omega` は線形算術（`+ - * (定数倍) / (定数) min max`）を自動で証明するタクティク。
  単調性・上限・範囲などの証明に使う。
- `Nat` は 0 以上の整数。引き算は 0 で頭打ち（`3 - 5 = 0`）。Python では `max(x-y, 0)` で再現する。
- 正本（Lean）を変えたら `lake build` で証明が壊れていないか確認し、生成物（oracle/docs）を作り直す。
  これが「正本 = Lean、ドキュメントとテストは常に生成物」という仕様駆動のサイクル。
