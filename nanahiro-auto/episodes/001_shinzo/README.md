# 001「この心臓は誰のものですか」

ナレーション（大谷（Vrew）、約5分）と字幕のタイミングはできています。場面画像だけ ChatGPT で作って差し替えます。

| ファイル | 内容 |
|---|---|
| script.txt | 台本（約2000字） |
| voice.mp3 / align.json | ナレーションと、文字ごとのタイミング |
| scenes.tsv | 場面画像18枚のプロンプト（S01〜S18） |
| scenes.json | 場面の切り替わり位置（build.py が使う） |
| build.py | 動画を組み立てるスクリプト |
| youtube_meta.txt | タイトル・説明文・タグ |

## 画像の差し替え
1. scenes.tsv の各行を ChatGPT で画像にし、`S01.png`〜`S18.png` の名前で保存する。
2. Google ドライブの「感動動画_完成用」の中に「001_shinzo」というフォルダを作って入れる。
3. 作業フォルダに `img/S01.png` … の形で置き、`python3 build.py <作業フォルダ>` を実行すると `final.mp4` ができる。
   画像がない場面は、仮の背景（色の光）のまま組み立てられる。

必要なもの：ffmpeg、Pillow、日本語フォント「Noto Serif CJK JP」
