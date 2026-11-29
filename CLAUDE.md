# CLAUDE.md

アルゴリズムのビジュアル教材集。
各テーマごとに **インタラクティブな Web 教材**（`docs/*.html`）と、それと対になる **講義用スライド**（`slides/*.pptx`、`scripts/make_*_pptx.py` で生成）をセットで用意する。
UI・解説はすべて日本語。テーマは「探索 → 状態空間 → 学習 → 生成」と AI 時代へ向かう流れで構成している。

## 教材セット一覧

| テーマ | Web 教材 | スライド生成 | 主な内容 |
|---|---|---|---|
| 整列 | `docs/sort.html` | `make_sort_pptx.py` → `sort.pptx` | バブル/選択/挿入/シェル/クイック/マージ/ヒープ |
| 迷路探索 | `docs/maze.html` | `make_maze_pptx.py` → `maze.pptx` | DFS / BFS / A* / ランダムウォーク、迷路生成(枝分かれ可変) |
| バケツ問題 | `docs/jug.html` | `make_jug_pptx.py` → `jug.pptx` | 状態空間グラフを DFS / BFS で探索 |
| バケツの問題（手動） | `docs/bucket.html` | （未作成） | 手動プレイ版：6つのルール（満たす/空にする/移す）を自分で選んで (0,0) から遷移。たどった道を状態グラフ（矢印）とツリー（枝分かれ・既出表示・クリックで巻き戻し）で表示。ゴール到達で手数と BFS 最短手数を比較 |
| 最適化 | `docs/grad.html` | `make_gradient_pptx.py` → `gradient.pptx` | 学習率/収束/発散/局所最適、オプティマイザ選択（SGD/Momentum/AdaGrad/RMSProp/Adam） |
| ビームサーチ | `docs/beam.html` | `make_beam_pptx.py` → `beam.pptx` | LLM の文章生成、貪欲(k=1) vs ビーム |
| レコメンド | `docs/recommend.html` | （未作成） | 協調フィルタリング：ユーザー/アイテムベース、コサイン/ピアソン類似度 |
| ニューラルネット | `docs/nw.html` | （未作成） | 2次元分類を小さなMLPが学習：順伝播/逆伝播/勾配降下、活性化関数、決定境界 |
| マルコフ連鎖 | `docs/markov.html` | （未作成） | 文字単位マルコフ連鎖（直前 N=1〜3 文字 ＝ 2〜4-gram）で『吾輩は猫である』(`neko.txt`)を学習し1文字ずつ生成：任意の書き出し(プロンプト)の続き・確率分布・くじ引き・温度・top-k/top-p・貪欲の暴走。解説 `docs/markov.md` |
| ニューラルネット2 | `docs/nw2.html` | `make_nw2_pptx.py` → `nw2.pptx` | nw.html を多層化：隠れ層 1〜4 層を選べる（深さ＝表現力 vs 勾配消失）。講義ノート `nw2.md`／TeX清書 `nw2.tex`（lualatex）→ `nw2.pdf` あり |
| MNIST | `docs/mnist.html` | （未作成） | 手書き数字認識のミニ版（フォントを低解像度化＋増強で生成）：クラス数・解像度・学習データ件数・隠れ層を選べる。教師データ（画像＋正解）と現在のネットの答えを間引いて表示し、教師あり学習を体感。パッドに手書きして認識も試せる |
| 三目並べ | `docs/ttt.html` | （未作成） | ルールベースAI：ミニマックス法 / αβ枝刈りでゲーム木を探索。人間と対戦し、AIの読み（深さごとの候補手・評価値・枝刈り）を再生。ノード数をミニマックスと比較 |
| ミニオセロ | `docs/othello.html` | （未作成） | 6×6 オセロ。深さ制限つきミニマックス法 / αβ枝刈り＋評価関数（石数差 / 位置の重み＋打てる手数）。人間と対戦し、AIの読み（候補手・評価値・枝刈り・パス）を再生。手の並び順で枝刈り効果を比較 |
| ハノイの塔 | `docs/hanoi.html` | （未作成） | 2タブの体験教材。①手動プレイ（柱クリックで移動・ルール違反は理由つき拒否・やり直し/戻す・ミッション・n別クリア記録・ヒントで「そのために…」の目標連鎖を表示）②再帰の可視化（円盤1〜7枚、盤面・コールスタック（①②③の進行）・コード行ハイライトを連動、現在の部分問題を強調、T(n)=2T(n−1)+1=2ⁿ−1）円盤枚数 n は全タブ共通。②の再生操作パネルは速度スライダと同じ設定バー内（その下の段） |
| モンテカルロ法 | `docs/monte.html` | （未作成） | 正方形に乱数で点を打ち π≈4×内側/N を推定。N を対数シークで増減（前進・逆再生）し、π̂ の推移（±2σ帯・別試行を重ね描き）と誤差の 1/√N 減少（両対数）、N=10^k ごとの表を表示。Nmax は 10³〜10⁶ |
| チューリングマシン | `docs/tm.html` | （未作成） | テープ・ヘッド・レジスタだけの機械（READ/WRITE/MOVE/INC/DEC/NEG/JUMP/IFZERO/IFNEG/CALL/RET）。手動操作とプログラム実行（ステップ/連続/高速）、サンプル（add/sub/mul/div/mod/gcd/fact/fib）。録画方式ではなく対話型マシン（逸脱：状態が連続的で巻き戻し不要） |
| BPE | `docs/bpe.html` | （未作成） | 文字単位のバイトペア符号化：隣り合うペアを数える→最多ペアを新トークンに併合、を frames に記録（数える/併合の2フェーズ）。トークン列・ペア頻度の棒・併合履歴（クリックでジャンプ）・トークン数の推移・学んだルールでの分割試行。学習テキストは『吾輩は猫である』第1章（日本語）と英訳 `neko_en.txt`（simple English）を埋め込み、ファイル選択（UTF-8/Shift_JIS）・貼り付けでも差し替え可。日本語 vs 英語の比較パネル（同じ併合回数での文字種・トークン数・圧縮率・推移グラフ・同義文の分割・併合ルール）、空白をまたぐ併合の ON/OFF |
| ユークリッドの互除法 | `docs/euclid.html` | （未作成） | 引き算版：A=B なら答え、A>B なら A−B、A<B なら B−A。小石（🪨、折り返し表示で個数制限なし・多いと縮小。取り除いた分は灰色で表示。デフォルト）／横棒グラフ／長方形（正方形を切り落とす）の3表示（この順のタブ）で減っていく様子を再生・逆再生。ステップ一覧クリックでジャンプ。再生操作パネルは速度スライダと同じ設定バー内（その下の段）に配置（逸脱） |
| エラトステネスのふるい | `docs/sieve.html` | （未作成） | 2〜N（30〜400）の格子で小さい素数の倍数を順に消し、残った数を素数とする。frames は「素数を選ぶ／倍数を1個消す／完了」の操作ごと。今消した数・二重に消した数・これから消す倍数の予告を色分け、素数一覧、素数ごとのログ（クリックでジャンプ）。「p×p から消す」最適化の ON/OFF と消した回数の比較表。再生操作パネルは設定バー内（その下の段）に配置（逸脱） |
| 論理回路 | `docs/logic.html` | （未作成） | スイッチと豆電球で AND（直列）/ OR（並列）/ NOT（リレー）、および NAND / NOR / XOR（階段スイッチ）。スイッチをクリックして点灯を確認、電流の流れを赤線で表示、真理値表は回路を実際にシミュレートして生成。全パターン自動再生。録画方式ではなく対話型（逸脱：入力が1〜2個で状態が即時に決まるため frames 不要） |
| 1ビット加算器 | `docs/adder.html` | （未作成） | `logic.html` の続き。半加算器（XOR＋AND）と全加算器（奇数判定の3段切替スイッチ＋多数決の並列回路）を、スイッチと2つの豆電球（和 S・繰り上がり C）で実現。同名のスイッチは連動（多接点）。2進の足し算表示・真理値表（回路から生成）・全パターン自動再生。対話型（逸脱：frames 不要） |
| GCD 練習 | `docs/gcd.html` | （未作成） | 手計算で互除法の練習：3題（2桁/3桁/4桁）の gcd を紙で解き、答えを入力。3つ入力すると「答え合わせ」が有効になり○×と正答数を表示。再読込/ボタンで新問題。対話型（逸脱：frames 不要） |
| 日本語 WordNet | `docs/wn.html` | （未作成） | 辞書引き（第1段階・**名詞のみ**）：日本語の見出し語から意味（synset）ごとに 品詞・同義語・定義・例文・上位の連なり・上位語/下位語ほかの関係を表示、チップのクリックで辞書をたどる。候補サジェスト・ランダム・`#語&synset` で履歴。今後、上位語の木などのビジュアル化へ発展させる。データ `docs/data/wnjpn.js`（名詞のみ約7.4MB・gzip 2.6MB、`scripts/make_wn_data.py` が日本語 WordNet 1.1 の `wnjpn.db` から生成）を `<script src>` で読み込む（逸脱：巨大データのため単一ファイル完結にせず外出し。file:// でも動く）。frames 不要の対話型 |
| 共通のご先祖さま | `docs/wnlca.html` | （未作成） | 空白区切りで2語（例：`チョコレート パン`）を入れると、2語の上位語の家系図をさかのぼり、いちばん近い共通の上位語(LCA)で出会う **V字ツリー**（SVG）を描く。各語から何歩か・2語の距離・LCA より上の連なり・複数の意味を持つ語は距離が最短になる意味の組で判定（葉の下に別名を表示）。`#語 語` で共有可。出題・得点は無し。データは軽量版 `docs/data/wn_tree.js`（名詞のみ約1.9MB・gzip 0.6MB、日本語の無い祖先は英語名で保持。`make_wn_data.py` が `wnjpn.js` と一緒に出力）。frames 不要の対話型（逸脱）。ファイル名は当初ゲーム案だった名残 |
| ワードすごろく | `docs/wnsugoroku.html` | （未作成） | 「猫からケーキまで何歩？」：空白区切りで2語を入れると、家系図を「上ってから下りる」道を蛇行するすごろく盤（スタート→↑上る→▲折り返し(共通のご先祖)→↓下りる→ゴール）に描き、駒を再生/戻る/シークで進める（frames＝マス番号。標準の playbar あり）。歩数と **Wu-Palmer 類似度 wup_similarity（0〜1）**（`2d/((d+len1)+(d+len2))`、d は共通上位語の深さ・根=1）を式つきで表示。複数の意味を持つ語は wup が最大になる意味の組を採用（NLTK の語レベル最大と同じ）。wup は NLTK と20組中19組一致、不一致は共通上位語の候補が同じ深さで並ぶ場合（NLTK は集合順で選ぶ不定動作、本教材は深い方を採用）。`#語 語` で共有可。データは `docs/data/wn_tree.js`（`wnlca.html` と共通） |
| 言葉の地図（サンバースト図） | `docs/wnsunburst.html` | （未作成） | 名詞の上位語→下位語の木（約4.5万 synset、根は「実体」）を **ズーム式サンバースト図**（canvas・外部ライブラリ無し）で表示。扇の幅＝含まれる葉の数、クリックでその枝へ拡大（アニメ）・中心クリックでひとつ上へ・パンくずと右の詳細（別名/深さ/子/道すじ）もクリックで移動、ホバーで詳細。色は見ている範囲内の角度で決まり、拡大すると枝ごとに色が分かれる。語の検索（地図上で赤＝その語、金＝根からの道すじを示して近くまで拡大）、見える層数（3〜7）。複数の親を持つ語は日本語名のある最初の親の下にだけ描く（木にするため）。データは `docs/data/wn_tree.js`（共通）。対話型（逸脱：frames 不要） |

**命名規約**: 1テーマ = 短い名前 `X` で統一 → `docs/X.html` / `scripts/make_X_pptx.py` / `slides/X.pptx`。

## ビルド・実行

```bash
python3 scripts/make_sort_pptx.py        # → sort.pptx を生成（他テーマも同様）
open docs/sort.html              # ブラウザで Web 教材を開く
open slides/sort.pptx                   # スライドを開く
```

- Web 教材は**単一ファイル完結・外部ライブラリ非依存**。サーバ不要、`open` でそのまま動く。
- スライド生成には **python-pptx**（環境に 1.0.2）。`python3` は `/Users/kimio/python-3.11.7`。
- JS 構文チェック: `node -e "...new Function(script)..."`（DOM は実行しないので構文確認のみ）。

## 共通カラーパレット（HTML / Python で一致させる）

**白基調（ライトテーマ）**。背景・パネル・文字などのニュートラル系は明るく、アクセント・状態色（黄/赤/青/緑/紫）はそのまま使う。

| 意味 | HEX | HTML 変数 | 役割の例 |
|---|---|---|---|
| 背景 | `#f4f6fb` | `--bg` | |
| パネル | `#ffffff` / `#eef1f7` | `--panel` / `--panel2` | カード背景 |
| 罫線 | `#d6dce8` | `--line` | |
| 文字 | `#1a2030` / `#5d6b82` | `--text` / `--muted` | 本文 / 補足 |
| アクセント | `#2f7fd9` | `--accent` | 見出し・強調・BFS |
| 黄 | `#ffd24a` | compare/frontier/cand | 比較中・候補 |
| 赤 | `#ff6b6b` | swap/current/ball | 交換・現在地 |
| 青 | `#2f5d8a` | visited | 訪問済み |
| 緑 | `#4ade80` | sorted/path/best/step | 確定・経路・最良 |
| 紫 | `#c084fc` | pivot/goal/minima/end | 基準・目標・最小値 |

補助色（テーマ固有）:
- **canvas 背景**: `#f7f9fc`（jug/gradient/beam/rec のキャンバス）。
- **maze の壁/通路**: 壁 `#2b3344` / 通路 `#e9edf5`（白地で「濃い壁・明るい通路」）。
- **明色面に乗せる濃文字**: `#06122a`（Python では `INK`）。バッジ番号・表ヘッダ（アクセント面）・明るいノードのラベル等。primary ボタン文字は白 `#ffffff`。
- **濃色面に乗せる淡文字**: `#e6ecf5`（Python では `ONDARK`）。訪問/未確定の濃いノードや枝刈りノードのラベル。

Python 側は同じ値を `RGBColor(0x..,0x..,0x..)` で定義。フォントは **Meiryo**（等幅は **Consolas**）。
（旧ダーク基調 `#0f1420` 系から白基調へ移行済み。HTML・pptx ともこのパレットで統一。）

## Web 教材の設計パターン（docs/*.html）

すべて同じ骨格・操作感で実装する。新規テーマもこれを踏襲する。

- **画面構成**: `header` → `controls`（アルゴリズム/パラメータ選択 + 速度スライダ）→
  `layout`（左: `stage` に canvas または棒、右: `side` に統計/性質/凡例カード）→ `playbar`。
- **フレーム録画方式（最重要）**: アルゴリズムは1ステップずつ状態を `yield`/push する
  **ジェネレータ or builder** で書き、各ステップのスナップショットを配列 `frames[]` に**全部記録**する。
  描画は `frames[cur]` を引くだけ。これにより**前進・逆再生・シーク**がすべて成立する。
  （例: `sort.html` の `record()`, `maze.html` の `dfsBfs()`, `jug.html` の `buildSearch()`,
  `grad.html` の `build()`, `beam.html` の `build()`）
- **共通の制御関数**: `rebuild()`/`regenerate()`（パラメータ変更で作り直し）, `renderFrame(i)`,
  `goTo(i)`, `play()`, `tick()`, `stop()`。`$ = id => document.getElementById(id)`。
- **playbar**: `⏮ / ◀ 戻る / ▶ 再生 / 次へ ▶ / ⏭` + `#progress` シークバー + `#stepLabel`（`i / 最大`）。
- **キーボード**: `←`/`→` で1ステップ、`Space` で再生切替（テーマにより `N`/`R` で再生成）。
- **速度**: スライダ値 → `setTimeout` の遅延に変換（おおむね `基準 - speed*係数` ms）。
- 状態は**コード（整数）で持ち**、`frames` には軽量スナップショット（`Uint8Array.slice()` 等）を保存。
- canvas は毎フレーム全再描画（要素数が中規模なので十分軽い）。グラフ系のエッジは弧で重なりを回避。

## スライド生成の設計パターン（scripts/make_*_pptx.py）

- **python-pptx**、16:9（`Inches(13.333) × Inches(7.5)`）、`slide_layouts[6]`（空白）。
- **実データで作図する**: スライド用の図は飾りでなく、**Python 側で実際にアルゴリズムを走らせた結果**
  （探索の訪問集合・経路、降下の軌跡、ビームの木など）を描く。再現性のため乱数は**シード固定**。
- **共通ヘルパ関数**（各スクリプトに同名で実装。新規もこれを流用）:
  `slide_bg`, `add_text`, `add_rect`, `add_oval`, `add_line`, `card`,
  `section_header`（= 一部スクリプトでは `header`）, `legend`。
  - `add_text` は本文中の `**…**` を**アクセント色＋太字**にインライン変換する（自前パーサ）。
  - グラフ/曲線は connector（`add_line`）と freeform（`build_freeform`）で描画。
- **スライド構成の定番アーク**: 表紙 → 概念 → 仕組み → 各アルゴリズム（統一レイアウト）→
  比較表（実数値）→ まとめ & 演習（対応する `docs/X.html` を案内）。
- **単位の注意**: 座標は EMU。`build_freeform` / connector の座標は **int(EMU)**。
  フォントサイズ `Pt(...)` は **100〜400000 の範囲**（EMU をそのまま渡さない。`rad/12700` で pt 換算）。

## OGP とサムネイル画像（scripts/make_ogp.py）

ブログ・SNS・note に URL を貼ったときのカード用に、各 `docs/X.html` の `<head>` に OGP タグを持たせ、サムネイル `docs/img/X.png`（**1200×630**）を置く。公開先は GitHub Pages（`main` の `/docs`）で、`og:image` は絶対 URL `https://kuramitsulab.github.io/AlgorithmDemo/img/X.png`。

```bash
python3 scripts/make_ogp.py              # og:image 未設定の教材にタグを入れて画像を撮る
python3 scripts/make_ogp.py sort --force # 指定教材の画像だけ撮り直す（--force なしは設定済みを skip）
python3 scripts/make_ogp.py --force      # 全教材を撮り直す
```

- **タグ**: `<title>` の「—」より前を `og:title`、後ろを `og:description` にする。`og:url` / `og:image`（+width/height）/ `twitter:card=summary_large_image` を `</title>` の直後に挿入。既に `og:image` があれば重複して入れない。
- **撮影**: Chrome ヘッドレス（`--headless --window-size --screenshot --virtual-time-budget=3000`）。HTML 本体は変えず、**一時コピーの `</body>` 直前に教材ごとの JS（`ADVANCE`）を差し込んで「少し進めた状態」にする**。進め方の例: frames 型は `stop(); goTo(frames.length*0.45)`、`bucket` は `apply` を数手、`ttt`/`othello` は `onCell` で AI に読ませた途中、`hanoi` は `goTab('viz')`。
- **構図**: ヘッダ・設定バー・**再生ボタンを写さない**。ページ全体を縦長ウィンドウ（高さ y+630）で撮り、`.layout`（なければ `.stage`）の上端 y から 1200×630 を **PIL で切り出す**。y は JS が `document.title` に書き出したものを `--dump-dom` で読む。`document.scrollTo()` はヘッドレス撮影で上半分が白く抜けるので使わない。
- **例外**（スクリプト冒頭の定数で調整）: `ANCHOR_TOP`（`logic`/`adder`/`tm`＝再生ボタンのない対話型なので先頭から撮る）、`ANCHOR_SEL`（`hanoi`＝`#modeViz .layout`）、`MARGIN`（切り出し位置の余白、既定 12px）。`gcd` は作業中のため `SKIP`。
- **データを外出しする教材**（`wn*.html` の `data/*.js`）：撮影用の一時コピーは別フォルダなので、`make_ogp.py` が `src="data/` を元の `docs/data/` の絶対パスに書き換えて読む。`ADVANCE` の JS はデータ読込・`init()` 後に走るので、`go('猫 犬',true)` / `render('犬')` のように教材の関数を直接呼べる。`wn` 系の切り出し基準は `ANCHOR_SEL`（`wnlca`＝`#out .res`、`wnsugoroku`＝`#out`）、`MARGIN`（`wnsunburst`＝4）で調整。
- 新テーマを足したら `ADVANCE` に進め方を1行足し、`make_ogp.py X` で生成する。画像を差し替えても貼り付け先（note・Facebook 等）は古い画像をキャッシュするので、`?v=2` を付けるかデバッガで再取得させる。

## WordNet データのライセンス表示（wn*.html 共通）

`docs/data/wnjpn.js` / `wn_tree.js` は日本語 WordNet 1.1（© 2009–2011 NICT ほか）と Princeton WordNet 3.0（© 2006 Princeton University）から作った派生データ。両ライセンスは「著作権表示と免責条項をすべての複製物に付ける／両機関の名称を宣伝に使わない」が条件なので、**このデータを読み込むページは必ずフッター `<footer class="lic">` を持つ**（出典・著作権表示・両ライセンス全文 `docs/data/LICENSE-wnjpn.txt` / `LICENSE-wordnet-princeton.txt` へのリンク）。新しい `wn*.html` を足すときも同じフッターを入れる。

## 編集の指針

- パラメータや題材を変えるときは `scripts/make_X_pptx.py` 冒頭の定数（例 `A,B,T=5,3,4`、`gen_maze(seed, braid)`）を編集して再生成。
- 配色・操作・スライド構成は**テーマ間で一貫**させる。逸脱する場合は理由を明確に。
- Web 教材に新アルゴリズムを足すときは「ジェネレータを1本書いて、選択肢・性質テーブルに登録」で済む設計を保つ。
