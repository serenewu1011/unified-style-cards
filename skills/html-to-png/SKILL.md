---
name: html-to-png
description: 把 html/ 裡的單頁 HTML 渲染成 png/ 的圖片，並自動檢查色票、淺色比例與版面是否溢出。當使用者說「把 HTML 轉成 PNG / 出圖 / 輸出圖卡」時使用。
---

# html-to-png：單頁 HTML → PNG

這個 skill 只負責「渲染與檢查」，**不改內容**。內容有問題時，回到 `notes-to-html`（或直接改筆記）。

## 指令（在專案根目錄執行）

```bash
python3 skills/html-to-png/render.py html/*.html              # 全部出圖，輸出到 png/
python3 skills/html-to-png/render.py html/01-card-diffusion.html --scale 2   # 單張、2 倍解析度
python3 skills/html-to-png/render.py html/*.html --strict     # 有任何警告就失敗（適合交件前）
```

需求：Python 3、`playwright`，以及 Chrome / Chromium（或 `playwright install chromium`）；有安裝 `Pillow` 才會做色彩比例檢查。
字體：Noto Serif CJK TC、Noto Sans CJK TC、Cardo（系統上要有，否則會退回預設字體，風格會跑掉）。

## 腳本做了什麼

1. 以 `.page` 的實際尺寸開啟頁面（尺寸由 CSS 的 `page--card / poster / slide` 決定）。
2. 等字體載入完成，只截 `.page` 元素 → `png/<同檔名>.png`。
3. **色票檢查**：頁面上出現任何色票外的顏色就警告（風格一致的自動化把關）。
4. **色彩比例檢查**：暖白 + 白 + 奶油 < 80%、或深色 / 線條面積過大就警告（確保維持淺色系）。
5. **版面檢查**：物件超出外框，或內容被容器切掉就警告。

## 出圖後一定要做的事：看圖

自動檢查抓不到的問題要用眼睛看：

- 文字有沒有孤字換行（單獨一個字或標點掉到下一行）？
- 文字有沒有貼到盒子內側的細線？
- 箭頭、徽章有沒有壓到框線？
- 拱拱的對話框尾巴有沒有對著頭頂（拱心石）？
- 跟前一張放在一起，是同一個系列嗎？（對照 `STYLE.md §9`）

發現問題 → 改 HTML 或筆記 → 重新執行 → 再看一次。把每次調整記到 `docs/SUBMISSION.md` 的「調整紀錄」。
