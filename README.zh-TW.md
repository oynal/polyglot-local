# Polyglot Local V10 — GPT 專用雙語翻譯擴充功能

[English](README.md) · [完整 V10 技術規格](docs/V10_SPEC.md) · [Codex 接手說明](CODEX_V10_HANDOFF.md)

V10 以完整 V9 專案為基礎，保留網頁翻譯、YouTube／Netflix 原生字幕擷取、120 秒漸進預譯、即時備援、診斷、選取文字與圖片框選翻譯。**翻譯引擎統一為 ChatGPT GPT**，移除 Google 免費、Google Cloud、Chrome 本機翻譯、Gemini、Claude。

## V10 主要變更

- 網頁翻譯、影片字幕翻譯、圖片／漫畫翻譯，各自獨立選擇 GPT 模型。
- 三種工作各自獨立設定推理強度：None、Minimal、Low、Medium、High、X-High。
- 推理強度會實際傳入 OpenAI Responses API 的 `reasoning.effort`，不只是介面設定。
- 依模型清單的能力資料及已知模型規格動態顯示選項；不支援的推理強度不會提供。選擇「模型預設」則不傳送 reasoning 參數。
- 快取升級為 V4，快取識別包含模型、推理強度、目標語言、工作類型、頁面範圍及上下文，避免不同設定共用舊譯文。

## 安裝

1. 解壓縮完整專案，安裝 Node.js 22 以上。無需 `npm install`。
2. 在專案根目錄執行 `node server/server.mjs`，保持終端機開啟，私下複製本機配對碼。服務只監聽 `127.0.0.1:18765`。
3. Chrome 開啟 `chrome://extensions/` → 開啟開發人員模式 → 載入未封裝項目 → 選取 `extension/` 資料夾。
4. 進入擴充功能設定，貼上配對碼並儲存。
5. 按 Continue with ChatGPT，確認登入網址為官方 `auth.openai.com`，完成授權後回設定頁重新整理狀態。
6. 按「取得／更新可用模型」，分別設定網頁、字幕、圖片的模型及推理強度。圖片模型必須支援影像輸入。
7. 重新載入 YouTube／Netflix 影片頁面，開啟原生字幕，再選擇雙語或僅譯文。

## 三組獨立設定

| 功能 | 模型 | 推理強度 |
| --- | --- | --- |
| 網頁／選取文字 | 獨立 | 獨立 |
| 影片字幕 | 獨立 | 獨立 |
| 圖片／漫畫 | 獨立 | 獨立 |

推理強度依模型能力不同，不保證六個選項每次都全部出現；例如 GPT-5.5／5.6／5.4 系列目前不提供 Minimal，GPT-6.2 Astra／Sol 不提供 None 與 Minimal。高推理強度可能增加 token 使用量與延遲。ChatGPT 訂閱額度並非無限，若帳號允許額外點數，可能產生額外用量。

## 字幕、相容性與測試

V10 保留 V9 的 YouTube／Netflix 字幕擷取與原生字幕渲染機制。120 秒為滑動預譯排程目標，不保證字幕軌一定能完整預讀；無法預讀時可選擇即時備援，但可能延遲。沒有 DRM 繞過、影音擷取或 Cookie 讀取。V9 的 YouTube／Netflix 使用回報不代表所有影片及平台版本均已驗證。Disney+ 尚無專用適配。

V9 歷史模擬結果保留於 `docs/v0.9.0-test-results.txt`，不是 V10 測試結果。V10 本機部署、ChatGPT 授權、實站字幕與瀏覽器整合測試交由 Codex 依 `CODEX_V10_HANDOFF.md` 和 `V10_TEST_PLAN.txt` 執行；不可將模擬測試描述為實站驗證。

## 隱私與費用

只有使用者啟動翻譯時，網頁文字、選取文字、字幕或框選圖片區域才會送往 OpenAI。OAuth 憑證與 V4 翻譯快取保存在本機，應用程式不會加密這些檔案。若有 V9 的 V3 快取，V10 不會讀取，使用者手動清除快取時會一併刪除。請勿分享配對碼或 `~/.polyglot-local/state.json`。詳見 [PRIVACY.md](PRIVACY.md) 與 [SECURITY.md](SECURITY.md)。

MIT 授權；本專案與 OpenAI、ChatGPT、Google、YouTube、Netflix、Disney 或沉浸式翻譯無官方隸屬關係。
