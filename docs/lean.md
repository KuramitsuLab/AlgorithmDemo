# lean.html 構想（未実装）

`prop.html`（真理値表）、`sat.html`（SAT）に続く論理シリーズの3つ目。
「表で確かめる」から「**証明を1手ずつ組み立てる**」へ進み、Lean 入門につなぐ。

## 1. ねらい

- 真理値表は全行を調べる方法（意味論）、Lean は推論規則を組み合わせて示す方法（証明）。この違いを体験する。
- Lean の実機は使わない。ブラウザ内の簡易エンジンが証明の状態を管理し、1手ごとに**本物の Lean のコード**を生成して見せる。最後にコピーして Lean で試せる。
- 対象は `prop.html` と同じ：情報以外の学生も履修する大学の講義。高校生でも読める程度。

## 2. 画面（操作する盤は左、読み取る情報は右）

```
┌ 問題：三段論法 ─────────────┐ ┌ Lean のコード ──────────┐
│ 仮定  [h1 : P→Q] [h2 : Q→R]   │ │ example (P Q R : Prop) :  │
│       [h3 : P]                │ │  (P→Q)∧(Q→R)→(P→R) := by  │
│ ゴール ┃ R ┃ ← 赤枠            │ │   intro h1                │
│ 使う手 [intro][apply][exact]  │ │   obtain ⟨h2,h3⟩ := h1    │
│        [constructor][left]…   │ │ ▶ apply h3   ←いまの行     │
│ ▲「ここを押すと証明が進みます」 │ │ ┌ この手の意味 ──────────┐ │
│ [ヒント] [1手戻す]             │ │ │ R を示すには Q を示せば…│ │
└───────────────────────────────┘ └ 表で確かめる ✓恒真 ────────┘
```

- **仮定**はカード、**ゴール**は赤枠。ゴールが複数あるときは「ゴール 1/2」で切りかえる。
- **使う手のボタン**は、いまの状態で使えるものだけ有効。仮定を選ぶ手（apply / exact / obtain / rcases）は、押すと対象の仮定を光らせて選ばせる。
- 命題の色は `prop.html` と同じ（P＝青 `#2f7fd9`、Q＝紫 `#9b5de5`、R＝青緑 `#14a39a`）。赤・黄・緑は状態色なので入力色に使わない。
- 吹き出し（赤系）：「ここを押すと証明が進みます」型。操作ボタン列の下に出し、OK で消す。
- 完了するとゴールが緑になり「証明完了（∎）」を出す。
- 右のコード欄は、操作のたびに1行ずつ増え、現在の手の行を強調する。行をクリックするとそこまで巻き戻せる。

## 3. 2つのモード（`bsearch.html` の「自分で／見る」と同じ型）

1. **自分で証明**（対話型・逸脱）：ユーザーが手を選ぶ。履歴を持ち、巻き戻しができる。
2. **お手本を見る**（frames 型）：エンジンが証明状態の**幅優先探索**で最短の証明を見つけ、frames に記録する。標準の playbar で前進・逆再生・シーク。
   - **ヒント**ボタンも同じ探索で次の1手を示す。
   - 迷路の BFS と同じ「状態空間の探索」であることを一言添える（教材全体の流れ：探索→状態空間）。

## 4. エンジン

状態：`{仮定の一覧, ゴールの列}`。使える手は次の8種類に絞る。

| 手 | 使える場面 | 効果 | 生成する Lean |
|---|---|---|---|
| `intro` | ゴールが A→B または ¬A | A を仮定に足す。ゴールは B（¬A なら False） | `intro h1` |
| `exact h` | 仮定 h がゴールと一致 | ゴールを閉じる | `exact h1` |
| `apply h` | h : A→B でゴールが B（h : ¬A でゴールが False も可） | ゴールが A になる | `apply h1` |
| `constructor` | ゴールが A∧B または A↔B | ゴールが2つに分かれる | `constructor` ＋ `·` |
| `left` / `right` | ゴールが A∨B | どちらかを選ぶ | `left` / `right` |
| `obtain` | h : A∧B | A と B に分ける | `obtain ⟨h2, h3⟩ := h1` |
| `rcases` | h : A∨B | 場合分け（ゴール2つ） | `rcases h1 with h2 \| h2` |
| `exfalso` | （どんなゴールでも） | ゴールを False にする | `exfalso` |

- ¬A は A→False として扱う（「¬ ＝ 矛盾を導く」という Lean の見方をそのまま体験させる）。
- 仮定の名前は `h1, h2, …` の連番にする。
- 古典論理（排中律・背理法）はエンジンに入れない。終わりの一言で触れるだけ（§6）。

## 5. 問題（各問題は `prop.html` の式と対応）

| # | 命題 | 学ぶ手 |
|---|---|---|
| 1 | P → P | intro, exact |
| 2 | P ∧ Q → P | obtain |
| 3 | P ∧ Q → Q ∧ P | constructor |
| 4 | P ∨ Q → Q ∨ P | rcases, left/right |
| 5 | (P→Q)∧(Q→R) → (P→R)　三段論法 | apply |
| 6 | (P→Q) → (¬Q→¬P)　対偶 | ¬ ＝ →False |
| 7 | (P∧Q→R) ↔ (P→Q→R) | ↔、カリー化 |
| 8 | P∧¬P → Q　（矛盾からは何でも） | exfalso |

## 6. prop.html との橋渡し

- 各問題に「表で確かめる」を付ける（`prop.html` のパーサを流用）。「表では恒真でも、証明は別の作業」を見せる。
- 終わりに一言：「P ∨ ¬P は表では恒真だが、Lean では排中律という道具が要る」（操作はさせない）。
- 「くわしく」に、手と論理記号の対応表（導入・除去）を置く。
- 記号は `prop.html` と同じ ¬ ∧ ∨ → ↔。Lean でも同じ記号で、→ は右結合、強さは ¬ ＞ ∧ ＞ ∨ ＞ → ＞ ↔ で一致する。

## 7. 検証済みの Lean コード

Lean 4.36.0 で、次の書き方がすべて通ることを確認済み（2026-12-08）。

```lean
example (P : Prop) : P → P := by
  intro h1
  exact h1

example (P Q : Prop) : P ∧ Q → Q ∧ P := by
  intro h1
  obtain ⟨h2, h3⟩ := h1
  constructor
  · exact h3
  · exact h2

example (P Q : Prop) : P ∨ Q → Q ∨ P := by
  intro h1
  rcases h1 with h2 | h2
  · right
    exact h2
  · left
    exact h2

example (P Q R : Prop) : (P → Q) ∧ (Q → R) → (P → R) := by
  intro h1
  obtain ⟨h2, h3⟩ := h1
  intro h4
  apply h3
  apply h2
  exact h4

example (P Q : Prop) : (P → Q) → (¬Q → ¬P) := by
  intro h1
  intro h2
  intro h3
  apply h2
  apply h1
  exact h3

example (P Q R : Prop) : (P ∧ Q → R) ↔ (P → Q → R) := by
  constructor
  · intro h1
    intro h2
    intro h3
    apply h1
    constructor
    · exact h2
    · exact h3
  · intro h1
    intro h2
    obtain ⟨h3, h4⟩ := h2
    apply h1
    · exact h3
    · exact h4

example (P Q : Prop) : P ∧ ¬P → Q := by
  intro h1
  obtain ⟨h2, h3⟩ := h1
  exfalso
  apply h3
  exact h2
```

実装時は、エンジンが生成する全問題のコードを実機の `lean` で再検証する。

## 8. 実装の順序

1. エンジン本体を Node で検証する（全問題を探索で解けること、生成コードが正しいこと）。
2. 生成コードを実機の `lean` で検証する。
3. 画面（自分で証明）、お手本（frames）、ヒントを作る。
4. サムネイル（`make_ogp.py` に進め方を追加）、`CLAUDE.md` の一覧に追記、`prop.html` と `sat.html` からリンクを張る。

## 9. 未決定事項

- 古典論理（背理法）の問題を足すか。既定：入れない。
- 問題数：8問か、初学者向けに5問に絞るか。既定：8問。
- 「Lean で試す」：コードのコピーボタンのみか、オンラインの Lean エディタへのリンクも置くか。既定：コピーボタンのみ。リンクを置く場合は公開前に URL を確認する。
- スライド（`make_lean_pptx.py`）は作るか。既定：未作成。
