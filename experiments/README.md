# 書き出し設定などを測ったスクリプト

`wiki/sources/` のページの「2026-11-30 実測」が指すスクリプト。1 つのフォルダが 1 つの問いで、合成した素材を作り、書き出し、数値を JSON で出す。Codex が 2026-11-30 に作って測り、2026-12-30 に Claude が 26 件とも回し直した。

```bash
bash experiments/run-twice.sh color-conversion loudnorm-sample-rate
```

渡した名前のスクリプトを 2 回ずつ回し、出力が同じなら表示する。素材と書き出した動画は一時フォルダに作り、終わると消える。素材を残すときは `SAVE_EXPERIMENT_INPUTS=1` を付ける（画像・音・動画は commit しない）。

## 要るもの

- ffmpeg・ffprobe 8.0.1（ほかの版では止まる。版で結果が変わりうるため）
- ブラウザを使う 8 件は、Playwright の Chromium Headless Shell 156.0.8078.4。場所が違うときは `CHROMIUM` で渡す。うち 7 件は Node.js 24.22.1 も使う（`NODE24` で渡せる）
- 日本語の字形と改行の 2 件は、macOS の書体（Hiragino Sans、PingFang SC）を使う

## 結果

2026-11-30 の出力は `results-2026-11-30-first.txt`（16 件）と `results-2026-11-30-second.txt`（10 件）。

2026-12-30 に同じ Mac で回し直すと、25 件は出力が同じだった。`cjk-glyph-selection` だけは、PingFang SC の画像のハッシュと、報告される書体名の表記（「蘋方-簡」→「PingFang SC」）が変わった。「`lang` を変えても同じ画像、書体を変えると違う画像」という結論は同じ。変わった理由は調べていない。

配信先での再符号化、ほかの OS・版での動作、人が見聞きしたときの評価は測っていない。
