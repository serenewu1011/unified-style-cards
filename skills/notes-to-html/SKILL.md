---
name: notes-to-html
description: 把 notes/ 裡的 .md 筆記做成「單頁」HTML（教學圖卡、海報或簡報頁），嚴格套用 STYLE.md 與 assets/style.css 的奶茶拱廊風（簡約歐式建築、淺色系）。當使用者說「把這份筆記做成圖卡 / 海報 / 簡報頁」時使用。
---

# notes-to-html：筆記 → 單頁 HTML

這個 skill 只負責「內容與結構」，**不負責渲染成圖片**（那是 `html-to-png` 的工作）。

## 輸入與輸出

- 輸入：`notes/NN-類型-主題.md`（開頭有 front matter：`type`、`size`、`title`、`mascot`、`stamp`）
- 輸出：`html/NN-類型-主題.html`（簡報多頁時，每頁一個檔：`NN-deck-頁碼-名稱.html`）
- 不得依賴網路：只引用 `../assets/style.css` 與 `../assets/*.svg`

## 步驟

1. **先讀 `STYLE.md`**（色票、線條、角色、固定元素、禁止事項）。
2. **讀筆記**，確認 `type`：
   - `card` → `<div class="page page--card">`（1080×1440）
   - `poster` → `<div class="page page--poster">`（1240×1754）
   - `slide` → `<div class="page page--slide">`（1920×1080）
3. **從既有範例複製骨架**，不要從零寫：`html/01-card-diffusion.html`（圖卡）、`html/02-poster-prompt.html`（海報）、`html/03-deck-*.html`（簡報）。
4. **依固定順序放元素**（每頁都要有）：
   1. 系列標示 `<div class="series" style="left:..; right:..; top:..">拱拱的 AI 畫圖小教室</div>`
   2. 標題銘牌 `<h1 class="title">`（一頁只有一個）
   3. 內容盒子 `.box`（底色依序 `box--white` → `box--cream` → `box--latte` 輪流）＋ 拱形徽章 `.num`（羅馬數字 I、II、III…；白底盒子用 `num--cream`）＋ 標題 `.h` ＋ 內文 `.p`
   4. 示意圖放進拱形窗 `.pic`（內放 `scene.svg`、`noise.svg` 或 inline SVG）
   5. 金句或小提醒 `.note`（上下雙線 + 菱形）；重點用 `.hl`
   6. 拱拱 `.mascot > img[src="../assets/arch-<pose>.svg"]`，可搭配 `.bubble`
   7. 頁尾 `.stamp`（內容來自筆記的 `stamp`）
5. **內容對應規則**：筆記的每個「步驟 / 要素 / 規則」＝一個盒子；「金句」＝`.note`；「小知識」＝奶油盒子 ＋ `.chip`；「說明（不上圖）」不要放進頁面。
6. **頁面的 `<style>` 只能寫位置與大小**（`left/top/width/height/padding/font-size`）。**不得**寫顏色、字體、邊框、陰影；SVG 的顏色用 `f-*`、`ln`、`s-ink` class。
7. **文字放不下時**：先回頭改筆記（刪字、改寫、在語意處手動 `<br>`），其次縮小字級；不要縮小線寬。同步把改好的文字寫回筆記。
8. **自我檢查**：跑一遍 `STYLE.md §9` 的清單，再交給 `html-to-png`。

## 骨架

```html
<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<title>標題 — 類型</title>
<link rel="stylesheet" href="../assets/style.css">
<style>/* 只放位置與大小 */</style></head>
<body>
<div class="page page--card"><div class="content">
  <div class="series" style="left:72px; right:72px; top:60px;">拱拱的 AI 畫圖小教室</div>
  <h1 class="title" style="position:absolute; left:72px; top:112px;">標題</h1>
  <!-- 盒子、金句、示意圖… -->
  <div class="mascot" style="left:696px; top:1060px; width:320px;"><img src="../assets/arch-draw.svg" alt="拱拱"></div>
  <div class="stamp" style="left:72px; right:72px; top:1352px;">ARCH · No.01 · 教學圖卡</div>
</div></div>
</body></html>
```
