# 《威尼斯商人・法庭交鋒》獨立舞台與排練項目 — 交接摘要

本資料夾已從原《我「AI」我家》對話完整獨立拆分出來，所有原始碼、影音與同步設定皆自包含於本目錄：

## 核心連結與路徑
- **本地永久目錄**：`/Users/yuechengzhang/Projects/creativity/demo-merchant-of-venice`
- **Google Docs 劇本源（自動同步源）**：https://docs.google.com/document/d/1n7JEgqgEcJUPUFGR5wG_KPfWU-yFaXXH6xfER4jsup4/edit
  - `doc_id`: `1n7JEgqgEcJUPUFGR5wG_KPfWU-yFaXXH6xfER4jsup4`
- **線上互動排練與舞台網站（GitHub Pages）**：https://zigzagyc.github.io/demo-merchant-of-venice-stage/
- **GitHub 公開唯讀倉庫**：https://github.com/zigzagyc/demo-merchant-of-venice-stage

## 已完成項目（目前最新 commit：`f222b36`）
1. **劇本與結構**：莎士比亞《威尼斯商人》第四幕第一場 3.5 分鐘精華版（`威尼斯商人_法庭交鋒_劇本.md`、`play_manifest.json`）。
2. **3 張 16:9 文藝復興威尼斯油畫背景**：`assets/bg_cover.jpg`、`assets/bg_courtroom.jpg`、`assets/bg_finale.jpg`。
3. **音訊套件**：
   - 27 句多角色 AI 語音（`audio/lines/L01.mp3`–`L27.mp3`，`-60dB`＋`80ms` 防截尾裁切），其中 `L20`（法庭群眾）與 `L27`（全體謝幕）採 4 聲線 `atempo` 齊聲＋柔和掌聲混音。
   - 巴洛克大鍵琴／弦樂原創法庭與謝幕配樂（`audio/sfx/venice_court_bgm.mp3`、`venice_finale_bgm.mp3`）。
4. **2D 卡通走位與 4 支話筒遞麥影片**：`video/威尼斯商人_動畫排練預覽.mp4`（1280×720，4 分鐘，1 把中央主審椅，4 支話筒零跨翼、僅 1 次舞台右側相鄰遞麥「巴薩尼奧 → ④青麥 → 鮑西婭」，0 瞬移／0 憑空出現）。
5. **互動網頁與文件包**：`index.html`（4 模式畫中畫切換、3 級盲背脫稿、隱藏控制台、已修復 `chorus` 自動播放）、Word（`威尼斯商人法庭交鋒_劇本.docx`）、手機大字版 A5 PDF（`威尼斯商人法庭交鋒_劇本_手機大字版.pdf`）、16:9 舞台投影簡報（`威尼斯商人_法庭交鋒_舞台簡報.pptx`）。

## 相關全局技能
- `gdrive-stage-publisher`（`/Users/yuechengzhang/.gemini/config/skills/gdrive-stage-publisher/SKILL.md`）：支援 Google Docs 增量同步、一角色一專屬 Google Doc（`role_docs_sync.py`）、經文／視覺背景／音樂與語音分權更新（`media_and_scripture_sync.py`）。
- `stage-rehearsal-builder`（`/Users/yuechengzhang/.gemini/config/skills/stage-rehearsal-builder/SKILL.md`）：舞台網頁、語音、影片與文件包生成引擎。
