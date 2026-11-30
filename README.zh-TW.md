# Polyglot Local V10.1 — GPT 與免費雙語翻譯擴充功能

[English](README.md) · [V10.1 技術規格](docs/V10_SPEC.md) · [Codex 接手說明](CODEX_V10_1_HANDOFF.md)

V10.1 以 V10.0 的完整專案為基礎，保留 GPT 模型／推理強度設定及 V9 的 YouTube／Netflix 字幕擷取、120 秒漸進預譯、原生字幕渲染、即時備援、診斷、網頁模式、選取文字與圖片框選功能。這次恢復兩種免費選項：**Google 免費網頁翻譯**與 **Chrome 本機 Translator API**。

## V10.1 主要變更

- 網頁翻譯與影片字幕可分別選擇 GPT、Google 免費或 Chrome 本機翻譯。
- 圖片／漫畫 OCR 仍使用 GPT Vision，不會假裝免費引擎可以辨識圖片。
- GPT 的網頁、字幕、圖片三組模型及推理強度設定完整保留；選擇免費引擎時，該工作不會呼叫 GPT，也不會消耗 ChatGPT 額度。
- Google 免費翻譯不需 API Key 或 ChatGPT 登入，但使用公開網頁翻譯介面，非 Google Cloud 正式 API，可能限流、變更或暫時失效。
- Chrome 本機翻譯使用瀏覽器內建 Translator API；首次需下載語言模型，支援時下載完成後可在裝置上離線翻譯。
- 不會在 Google 免費翻譯失敗時自動切換 GPT，也不會產生未經同意的付費用量。

## 翻譯引擎比較

| 引擎 | 網頁 | 字幕 | 圖片／漫畫 OCR | 是否需 ChatGPT | 文字傳輸 |
| --- | --- | --- | --- | --- | --- |
| ChatGPT GPT | ✓ | ✓ | ✓ | 符合資格的帳號 | 傳送至 OpenAI |
| Google 免費 | ✓ | ✓ | — | 否 | 經 HTTPS 傳送至 Google |
| Chrome 本機 | ✓ | ✓ | — | 否 | 模型下載後在裝置上處理 |

網頁與字幕引擎可在擴充功能彈出選單中獨立選擇。GPT 模型及推理強度在設定頁分別設定。Chrome 本機翻譯另需選擇原文語言；目前程式提供英文、韓文、日文、簡體／繁體中文、法文、德文及西班牙文等常見選項，實際可用語言組合由 Chrome 決定。

## 安裝

1. 解壓縮完整專案，安裝 Node.js 22 以上。無需 `npm install`。
2. 若使用 GPT 或 Google 免費翻譯：在專案根目錄執行 `node server/server.mjs`，保持終端機開啟，私下複製本機配對碼。服務只監聽 `127.0.0.1:18765`。
3. Chrome 開啟 `chrome://extensions/` → 開啟開發人員模式 → 載入未封裝項目 → 選取 `extension/` 資料夾。
4. 若使用 GPT 或 Google 免費翻譯，進入擴充功能設定貼上配對碼並儲存。
5. 若使用 GPT，按 Continue with ChatGPT，確認登入網址為官方 `auth.openai.com`，完成授權後回設定頁重新整理狀態。
6. 在擴充功能彈出選單，分別選擇網頁與字幕引擎。
7. 若選 Chrome 本機翻譯，選擇原文語言，再按「準備 Chrome 本機翻譯」。首次使用會下載模型；準備完成後再啟動網頁或字幕翻譯。Chrome 本機網頁／字幕翻譯不需要 ChatGPT 登入或 Node 服務。
8. 若使用 GPT，按「取得／更新可用模型」，分別設定網頁、字幕、圖片的模型及推理強度。圖片模型必須支援影像輸入。
9. 重新載入 YouTube／Netflix 影片頁面，開啟原生字幕，再選擇雙語或僅譯文。

## GPT 模型與推理強度

| 功能 | 模型 | 推理強度 |
| --- | --- | --- |
| 網頁／選取文字 | 獨立 | 獨立 |
| 影片字幕 | 獨立 | 獨立 |
| 圖片／漫畫 | 獨立 | 獨立 |

推理強度依模型能力不同，不保證六個選項每次都全部出現；不支援的值不會顯示。選擇模型預設時不傳送 `reasoning.effort`。高推理強度可能增加 token 使用量與延遲。ChatGPT 訂閱額度並非無限。

## 免費引擎限制

### Google 免費翻譯

- 使用 `translate.googleapis.com/translate_a/single` 公開網頁翻譯介面，不是 Google Cloud Translation 正式 API。
- 不需要 API Key、ChatGPT 登入或付費帳號；但 Google 可限流、封鎖或變更介面，服務不保證可用性。
- 文字會經 HTTPS 傳送至 Google。請勿用於機密或受保護內容。
- 遇到 HTTP 429、網路錯誤或格式改變時會顯示錯誤，不會自動改用 GPT。
- 需要本機 Node.js 服務執行，因為擴充功能透過本機服務安全地呼叫翻譯端點。

### Chrome 本機翻譯

- 需要支援 Translator API 的桌面版 Chrome（官方文件列出 Chrome 138 起），不支援 Chrome 行動版；其他瀏覽器不保證。
- 可用語言組合依 Chrome 內建模型而定。首次使用需下載模型，下載時間取決於網路及裝置。
- 模型下載完成後，翻譯在裝置上進行，文字不會傳送至 Google 或 OpenAI。
- 每個分頁需要先按「準備 Chrome 本機翻譯」；更改目標語言或原文語言後需重新準備。
- 本機引擎不提供 GPT 式上下文推理，也不支援圖片 OCR。

## 字幕、相容性與測試

V10.1 保留 V9 的 YouTube／Netflix 字幕擷取與原生字幕渲染機制。120 秒為滑動預譯排程目標，不保證字幕軌一定能完整預讀；無法預讀時可選擇即時備援，但可能延遲。沒有 DRM 繞過、影音擷取或 Cookie 讀取。Disney+ 尚無專用適配。

`node --test tests/*.test.mjs` 涵蓋 GPT reasoning、Google 免費翻譯路由／快取／限流，以及本機配對與授權隔離。Playwright mock 測試涵蓋 Chrome 本機翻譯及 V9 頁面／字幕回歸。這些測試不等於真實 Google、ChatGPT、YouTube 或 Netflix 線上服務已完成驗收；請依 `V10_1_TEST_PLAN.txt` 由 Codex 執行本機部署及實站測試。

## 隱私與費用

- GPT：只有選擇 GPT 並啟動翻譯時，相關文字／圖片才會送往 OpenAI。OAuth 憑證與快取留在本機。
- Google 免費：只在選擇此引擎時，網頁文字或字幕才會經 HTTPS 傳送至 Google；可能限流，沒有自動付費備援。
- Chrome 本機：模型下載後，翻譯文字在裝置上處理；Chrome 可能需先下載語言模型。
- OAuth 憑證與 V4 快取位於 `~/.polyglot-local/`，不由應用程式加密。快取可能包含譯文，請勿分享 `state.json`、配對碼或快取檔案。

詳見 [PRIVACY.md](PRIVACY.md) 與 [SECURITY.md](SECURITY.md)。MIT 授權；本專案與 OpenAI、Google、YouTube、Netflix、Disney 或沉浸式翻譯無官方隸屬關係。
