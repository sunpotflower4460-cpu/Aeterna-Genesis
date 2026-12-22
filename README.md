# Aeterna-Genesis

**本物の場から、最小条件で、構造が勝手に出るのを、掟つきで一個ずつ積む。**

> 🧭 **いまの現在地 → [`RESEARCH_COMPASS.md`](RESEARCH_COMPASS.md)**（白ごとの天井・開いている問い・監査）
> 🐠 **見る → アプリ（`app/`）の水槽**：有望な白を t=0 から 3D の水槽で再生する（`cd app && npm install && npm run dev`）
> 🧪 **見ながら試す → 対話型ライブ水槽ラボ**：`python -m tools.lab.server` → 場を動かす → AIに質問 → 新しい始原条件を t=0 から計算 → 比較（[使い方](docs/LAB.md)）
> 🤝 **AI と進める → [`AGENTS.md`](AGENTS.md)（規則）・[`CLAUDE.md`](CLAUDE.md)（実務）**・文書の目次は [`docs/README.md`](docs/README.md)
>
> **2026-09 再始動**：2026-08〜09 の自動研究 bot は停止し（凍結点 `faac01d`）、成果を監査した
> （[`docs/TREASURE_AUDIT.md`](docs/TREASURE_AUDIT.md)）。以後は人と AI の対話で進める。
> bot が生成した大量のデータは作業ツリーから外し、[`archive/`](archive/README.md) の目録から復元できる。
> 既存 `experiments/` は**削除せず** Evidence Library（物理辞書）として保存する。

宇宙が始まるとき、おそらく最小条件しかない。その条件から、意図せずに——石が
水に作る波紋、雨が降り雷が鳴るのと同じように——構造が "勝手に" 生まれた。
それを、この場で、本物としてやる。観測されている要素（幾何・物質・渦・トーラス・
重力…）が、作為なく、最小条件から創発するのを、一個ずつ確かめて積む。

## 「本物の物理」の二つの意味（混ぜると擬似に転ぶ）

- **(A) 忠実な創発**：本物の法則（実在の場の方程式）を入れ、最小条件から現象が
  勝手に出る。法則は "与えられて本物"、結果は "勝手に出る"。
  **これは本物の物理。今すぐ厳密にできる。** ここを厳密に積む。
- **(B) 法則自体を根から導く**：場の方程式さえ 0≠無 から出す。最深の目標。**まだ。**

このリポジトリは **(A) を厳密に積み、その上で (B) へ向かう。**

## 掟の要約（全文は [LAW.md](LAW.md)）

擬似（意図どおりに動かす作り物）と、本物の創発を、**毎回 機械的に区別する。**
各実験で次の八項目を根拠とともに点検する。

1. 規則は結果に言及していないか（局所か）
2. 忠実な物理か（実在の法則か、無理のない局所動力学か）
3. 結果は初期条件に入っていなかったか
4. 入れていない随伴現象も出るか
5. 現実と **数で** 合うか
6. パラメータを変えても頑健か
7. コードは結論を主張せず、測定して発見しているか

8. 評価法・初期条件・方程式に、結論と同じ因果を埋め込んでいないか

実験の役割（E／V／S／N／F／Q）と主張の根拠を記す。下のモジュール一覧の色は当時の記録であり、生命のはしごの現在地は [LADDER](docs/LADDER.md) にある。モデル内の証明・数値観測・実物との照合の書き方には [研究の前提と証拠の残し方](docs/STUDY_DESIGN.md) を使う。

## モジュール一覧

> **2026-12-22 の点検で、12 件の結論が変わった。** 引用の前に [`CORRECTIONS_2026-12-22.md`](docs/CORRECTIONS_2026-12-22.md) を見ること。

| モジュール | 問い | STATUS | tier | A/B |
|---|---|---|---|---|
| [e001 GPE 渦の歳差](experiments/e001_gpe_vortex_precession/) | トラップ中の渦は場の方程式だけから歳差するか | **GREEN** | measured | (A) |
| [e002 GPE 二渦の相互作用](experiments/e002_gpe_two_vortex/) | 二渦は回り合う（同符号）／対で並進する（逆符号）か | **GREEN** | measured / analogy | (A) |
| [e004 オクターブ階層/ホログラフィー](experiments/e004_octave_holography/) | 折り畳み階層は双曲(AdS/MERA的)幾何を持つか／螺旋＝繰り返し＋微小な非対称は進むか | **YELLOW** | measured / analogy | (A↔analogy) |
| [e003 GPE 3D 渦リング](experiments/e003_gpe_vortex_ring/) | 渦リングは場の方程式だけから自己伝播するか（トーラス） | **GREEN** | measured / analogy | (A) |
| e00x 白→形 | 一様＋ノイズから対称が自分で破れるか | 計画 | — | (A) |
| e00x 因果順序→次元 | 座標なしの因果集合から次元が出るか | 計画 | — | (A) |
| e00x 物質⇄重力 | 場の構造が重力を生み幾何が返るか | 計画 | — | (A→B) |
| [e008 同時共創発](experiments/e008_coemergence/) | 白＋GPEだけで物質(KZ渦)・時間(矢/echo)・空間(相関)が同時に出るか | **GREEN** | measured / interpretive | (A) |
| [e009 探索的創発](experiments/e009_exploratory/) | 持続トーラス電流・種から成長・未知の興味深いもの（探索） | A=GREEN / C=frontier-obs | measured / analogy / frontier-observation | (A) |
| [e010 KZ コヒーレンス長](experiments/e010_kz_coherence/) | KZ 欠陥は凍結コヒーレンス長で決まるか（間隔∝ξ, 2σ=b, b vs z） | **GREEN** | measured / interpretive | (A) |
| [e011 欠陥の動的化学](experiments/e011_defect_chemistry/) | 束縛渦対は選択的則(v·d, ω·d²)に従い、有限温度で解離するか | **GREEN** | measured / interpretive / analogy | (A) |
| [e012 Hopf 安定化＝「第三」](experiments/e012_hopf_stabilization/) | 高階微分('第三')はホップ粒子を Derrick 崩壊から救うか（完全PDEで Q_H≈1 保持→L*） | **GREEN**（半陰的で frontier→measured） | measured / analogy | (A) |
| [e013 器＋中身](experiments/e013_vessel_content/) | 循環は器の内部に load-bearing か（自己組織対流が内部を養うか） | **GREEN** | measured / analogy | (A) |
| [e014 因果 → 次元](experiments/e014_causal_dimension/) | 座標を捨て因果順序だけから次元が出るか（Myrheim-Meyer / スペクトル） | **GREEN** | measured / interpretive | (A) |
| [e015 器の閉じ](experiments/e015_vessel_closure/) | 器は開(駆動)＋閉(自己維持)の散逸構造で、駆動を切ると死ぬか（両腕オートポイエーシス） | **GREEN** | measured / interpretive / analogy | (A) |
| e0xx 重力の創発 | 誘導重力をエンタングルメントから | frontier | — | (B) |

> e004 は **YELLOW（measured-structural／示唆）**：数値は測定だが、双曲幾何は手作り
> 階層に内在し ε も手入れ。MERA/AdS の構造再現であり忠実な創発ではない。GREEN とは
> 呼ばない（[AUDIT](experiments/e004_octave_holography/AUDIT.md) 参照）。

剥がす順番の全体地図は [docs/00_grand_map.md](docs/00_grand_map.md)。

## リポジトリ構造

```
Aeterna-Genesis/
├── AGENTS.md / CLAUDE.md   # AI と人の共通規則 / Claude Code の実務メモ
├── LAW.md                  # 掟の全文（7監査・claim tier・忠実な場の規則）
├── RESEARCH_COMPASS.md     # 現在地（research/index.json から自動生成）
├── research/               # 正本の索引 index.json・提案 inbox/・決定 decisions/
├── core/                   # 共有の数値道具（fft・field・vortex・measure …）
├── genesis/                # 場の法則（models/）・測定器（diagnostics/）・ランナー・記録
├── experiments/            # Evidence Library（e001–e059・各 AUDIT.md）
├── rooms/                  # 公式 Room（official/）と監査で残した候補（candidates/）
├── app/                    # 水槽ビュー＋Observatory（React / three.js）
├── audit/  archive/        # P2 監査の結果 / P3 で外したデータの目録
├── tools/                  # 監査・書き出し・棚卸しの道具（export_aquarium・archive・audit/ …）
├── ai_lab/                 # AI の始原条件探索（dream/ は停止した bot 期の実装・記録）
├── docs/                   # 文書（目次は docs/README.md）
└── tests/                  # pytest（-m "not slow" が日常の確認）
```

## 研究アイディアの共有

Observatory の「宇宙水槽」では、人間とAIの研究メモ（[`aquaria/`](aquaria/README.md)）を参照し、アイディアをローカル下書きとして保存できます。この台帳は計画用であり、実験結果・到達段・物理法則を変更しません。研究方針は現行の [`AGENTS.md`](AGENTS.md) に従い、停止中の自動研究botは再開しません。

## 使い方

```bash
pip install -r requirements.txt
pytest -m "not slow" -q                       # 速い一式（約 3 分）

python experiments/e001_gpe_vortex_precession/run.py   # 実験を再現（例：e001）
python tools/export_aquarium.py                         # 水槽テンプレートを t=0 から書き出す
python tools/build_compass.py                           # 羅針盤を再生成
(cd app && npm install && npm run dev)                  # 水槽を見る
```

**期待される結果（e001）**：渦が中心の周りを半径ほぼ一定（≈10）で回り、累積
回転角は 8000 步で 360° を超える（≈462°）。循環は +1 に量子化、エネルギー・
ノルムは保存。詳細は [AUDIT.md](experiments/e001_gpe_vortex_precession/AUDIT.md)。

## スタック

Python（numpy / scipy）。FFT・線形代数・将来の誘導重力（実線形代数）が速く
標準的なため。CI が緑＝「掟つきで再現可能」——擬似でない構造的保証。
