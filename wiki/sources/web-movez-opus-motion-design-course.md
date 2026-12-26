---
type: source
summary: Opus 5.5 公開（2026-09-22）直後に流行した「コードで描くモーション動画」を 12 段階の制作工程として整理した X の長文（Movez, 2026-09-27）。「プロンプトは動画の10%、残り90%はハーネス」。参照の文法、seek(t) の描画エンジン、同じ時間軸の音、自分のフレームを見て採点する批評ループ
video_types: [promo]
sources:
  - Movez（@0xMovez）「How to build motion design studio with Opus 5.5」X 長文、2026-09-27
  - Tweet のメモの wiki（非公開）の sources/movez-opus-motion-design-course.md と raw/2026-09-30-0xmovez-opus-motion-design-course.md（西尾が 2026-09-30 に貼った本文。この wiki ではその要約から書いた）
---

# Movez「How to build motion design studio with Opus 5.5」（2026-09-27）

- 著者: Movez（@0xMovez）、X の長文、2026-09-27
- **読み方の注意**: この wiki では元の投稿を開いていない。西尾が 2026-09-30 に Tweet のメモの wiki（非公開）に貼った本文の、Tweet のメモの wiki（非公開）側の要約（`sources/movez-opus-motion-design-course.md`）から書いた。再生数・「12時間」などの個別の数字は、Tweet のメモの wiki（非公開）でも元投稿で確かめていない

## 書いていること

- Opus 5.5 は動画を直接出力できない。流行した動画はどれも、**時刻 t のフレームを描く純関数 `seek(t)` をモデルが書き、headless ブラウザで 1 枚ずつ撮って ffmpeg でつないだもの**、と書いている
- 「ワンショット」と書かれた作品の裏には 9,500〜19,000 字の指示書・スキル・API キー・12 時間の自律実行があることが多い、と Claude Code チームの Thariq の言葉を引いている。標語は「プロンプトは動画の10%、残り90%はハーネス」
- 差分を 4 つに分けている（Tweet のメモの wiki（非公開）の整理）:

| 欠けているもの | 記事の処方 |
|---|---|
| 参照 | 好きな動画を 0.5 秒ごとに切り出して style_guide.md を書かせる。「参照の文法を取り、内容は取らない」 |
| 描画エンジン | `seek(t)`＋閉形式のスプリング＋種付きの乱数（決定的に描き直せる） |
| 音 | 合成するなら絵と同じ時間軸で。既存曲なら librosa で拍を測って `beats.json` |
| 自分のフレームを見ること | 1 拍 1 枚のコンタクトシートと 360px 幅のスマホ試験を見て、フック・可読性・動き・変化・音の同期を 10 点満点で採点。ワースト 3 を直し、全項目 8 点以上まで回す |

- 既定で出てくる見た目（グラデーション背景に中央の文字、全部フェードイン、四隅のラベル、汎用のパーティクル）は「禁止リスト」として house rules に書け、としている
- 一行プロンプト（「履歴書用のショーリール」）は、**エンジンの試験にはなるが、アイデアの試験にはならない。アイデアを含んでいないから**。同じ一行から似た動画が大量に出る現象を、athemeroy のデータセットが "brief contagion" と呼んでいる、と紹介している

## この wiki の経験との突合

- **描画の方式は西尾の方式と独立に一致していた**: canvas＋`renderFrame(f)`＋puppeteer＋ffmpeg、BGM は numpy の合成（[[exp-html-capture-pipeline]]。2026-09-25 の [[exp-nishio-showreel]] から）
- **showreel の 15 秒版の依頼文は、この記事の言う一行プロンプトの形だった**（[[exp-nishio-showreel]]、[[exp-timeline-2026]]）
- **Polis のエヴァ OP 様式の動画は、記事を読む前に記事の段階をなぞった**（Tweet のメモの wiki（非公開）の突合節）: v1 は「しょぼい」（記事の言う "mid" な一回目）。v2 で効いたのは参照の文法で、映像ではなく Wikipedia の構成記述（90 秒・84 カット、平均 1.07 秒）を使い、v1 のカットが 4.5 秒と 4 倍以上遅いのが主因と分かった。v3 に記事の批評ループを当てると、アウトロ 10 秒の静止クレジットが「死んだ拍」だとコンタクトシートで初めて見えた（[[exp-polis-magi-op]]）
- 「文章で書かれたショット構造でも参照として働く」は記事に無い観察（Tweet のメモの wiki（非公開））

## 記事に無いこと・食い違うこと（Tweet のメモの wiki（非公開）の整理）

- 汎用の採点軸（「最初の 2 秒でフック」）と参照の文法がぶつかる。エヴァ OP は静かな青い点で始まる。様式を借りるときは、どの採点軸を参照の文法が上書きしてよいかを決める必要がある
- 参照の入手そのものが制約になる（商用アニメの OP を保存する経路は限られる）
- 既存曲を使う場合の権利（作曲の権利と原盤の権利は別）を扱っていない


## Updates

- 2026-11-09（第 2 回サーベイ、opus の担当の読みから）: 記事の本文は Substack 版 https://movez.substack.com/p/how-to-build-motion-design-studio （掲載 2026-10-04）で読める。上の「元の投稿を開いていない」は、この版で確かめ直せる
- 同: 「9,500〜19,000 字…12 時間…と Thariq の言葉を引いている」のうち、約 9,600 字と 12 時間は Donald Jewkes の側の数字で、Thariq が言ったのは「投稿は one-shot、プロンプトは 1 万字で、良い見立てと skill・例・API キー付き」まで（[[web-opus-donaldjewkes-claude-pop-brief]]）
- 同: "brief contagion" は athemeroy の repo の 2026-09-26 版 README の表の注釈 1 行に出ただけで、定義も測定も無く、翌日の commit「tighten source claims」で消えた。出力の似通いを測った資料は見つからなかった（[[web-opus-athemeroy-awesome-opus-5-5-videos]]）。repo は awesome-claude-5-5-videos に改名済み

## Open Questions

- 「全項目 8 点以上まで回す」自己採点は、[[experience-lessons-2026-11]] の「機械の QA に通っても見やすさは保証されない」とどう両立するか。採点が人間の評価とどこまで合うかは、Polis では修正版をレンダリング前に止めたので確かめていない
