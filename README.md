# 濱線 - 繪馬 Lyrics

Lyricist: ALu

給主唱用的台語歌詞發音頁：點有底線的詞聽單詞，按 ▶ 聽整句。

- `index.html`：成品，單一檔案，音檔已內嵌
- `lyrics.txt`：歌詞與台羅，改這裡
- `template.html`：版面
- `build.py`：執行 `python3 build.py` 重新產生 `index.html`（需要 `curl`；有 `ffmpeg` 會順便調整音量）

## 部署到 Vercel

匯入此 repo，Framework Preset 選 Other，Build Command 留空。改完歌詞要先在本機執行 `build.py`，再推上來。

## 來源

- `audio/word/moe-*.mp3`：教育部《臺灣台語常用詞辭典》，CC BY-ND 3.0 TW
- 其餘音檔：意傳科技台語語音合成
- 字型：Noto Sans，SIL Open Font License 1.1
