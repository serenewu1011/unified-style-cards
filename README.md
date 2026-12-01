# 拱拱的 AI 畫圖小教室：統一風格圖像 Agent

用一套固定的風格規則（**奶茶拱廊風**：簡約歐式建築、白色與奶茶色的淺色系），把同一份流程做出**不同用途、不同尺寸**的作品：
教學圖卡、海報、簡報，風格一致。

![三個作品總覽](docs/overview.png)

## 三個作品

| 作品 | 檔案 | 尺寸 |
|---|---|---|
| 教學圖卡：擴散模型怎麼畫圖？ | [`png/01-card-diffusion.png`](png/01-card-diffusion.png) | 1080×1440（3:4） |
| 海報：好提示詞的 5 個要素 | [`png/02-poster-prompt.png`](png/02-poster-prompt.png) | 1240×1754（A4） |
| 簡報：聊天機器人也會畫圖？（3 頁） | [`png/03-deck-1-cover.png`](png/03-deck-1-cover.png)、[`2-flow`](png/03-deck-2-flow.png)、[`3-style`](png/03-deck-3-style.png) | 1920×1080（16:9） |

## 流程：筆記 → HTML → PNG

```
notes/  ──(skill: notes-to-html)──▶  html/  ──(skill: html-to-png)──▶  png/
內容筆記 .md                          單頁網頁（只有內容與結構）            成品圖片
```

| 資料夾 / 檔案 | 用途 |
|---|---|
| `STYLE.md` | **專案指示（風格規則）**：色調、筆觸、角色、構圖、字體、禁止事項、驗收清單 |
| `notes/` | 第 1 步：每個作品的內容筆記 |
| `html/` | 第 2 步：單頁 HTML，只能引用 `assets/style.css` |
| `png/` | 第 3 步：成品圖片 |
| `assets/` | `style.css`（唯一的風格定義）、拱拱 SVG、示意小圖、產生角色的腳本 |
| `skills/notes-to-html/` | 第 2 步的 skill 說明 |
| `skills/html-to-png/` | 第 3 步的 skill 說明 + `render.py`（渲染並自動檢查色票、淺色比例與版面） |
| `prompts/image-model-prompts.md` | B 路線：給 ChatGPT / Gemini 等生圖模型用的提示詞 |
| `docs/SUBMISSION.md` | 作業繳交文字草稿（含調整紀錄） |

## 風格一覽

- **色調**：7 個淺色——暖白牆、白、奶油、淺奶茶、奶茶（線條）、深暖灰棕（只給文字）、淡腮紅。實測暖白 + 白 + 奶油佔 82～89%。
- **筆觸**：奶茶色細線的**雙線框**、近乎直角、柔和擴散陰影；招牌造型是**拱形**（序號徽章、示意圖窗、角色身體）。
- **角色**：「拱拱」是一座會動的小拱門，頭頂拱心石、腳下基座，只換手勢與表情。
- **構圖**：雙線外框、左上系列標示、奶油色標題銘牌、羅馬數字、金句上下雙線與菱形、頁尾小字。
- **字體**：襯線粗體標題（Noto Serif CJK TC）、細黑體內文（Noto Sans CJK TC）、Cardo 羅馬數字。

## 為什麼風格能一致

- **風格只定義一次**：色票、線條、雙線框、字體全在 `assets/style.css`，三種尺寸共用；HTML 只能引用，不能自己寫顏色。
- **角色是素材，不是每次重畫**：拱拱由 `assets/make_mascot.py` 產生，身體與臉共用同一組常數，只有手臂與道具會變。
- **自動把關**：`render.py` 每次出圖都檢查「有沒有色票外的顏色」「淺色比例是否 ≥ 80%」與「有沒有東西超出外框」。
- **固定元素**：雙線外框、系列標示、標題銘牌、羅馬數字徽章、拱拱、頁尾，每個作品都有。

## 重新產生所有圖片

```bash
pip install playwright pillow   # 並安裝 Chrome 或執行：playwright install chromium
python3 assets/make_mascot.py   # 重新產生拱拱與示意圖 SVG（可省略）
python3 skills/html-to-png/render.py html/*.html --strict
```

需要系統字體 **Noto Serif CJK TC**、**Noto Sans CJK TC** 與 **Cardo**；沒有的話會退回預設字體，風格會跑掉。
（`png/` 裡的圖片已經渲染好，直接使用就可以，不需要重跑。）

## 放上 GitHub

```bash
git init
git add .
git commit -m "統一風格圖像 Agent：奶茶拱廊風"
git branch -M main
git remote add origin https://github.com/<你的帳號>/<repo 名稱>.git
git push -u origin main
```
