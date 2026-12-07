# Render 免費私人測試部署指南
## 已確認決策
Render Free、單人私人測試、OpenAI 預設關閉、不持久化出生資料。未建立服務。
## 步驟
1. 登入 https://dashboard.render.com/ ，New > Blueprint。
2. 連結 GitHub 儲存庫 Pandawhoa/daily-astrology，分支 main，使用根目錄 render.yaml。
3. 確認僅建立 Free Web Service，不建立付費資源。輸入 APP_PASSWORD（建議密碼管理員產生至少24個隨機字元）；APP_SECRET_KEY 由 Render 生成。AI_ENABLED 保持0。
4. 確認並建立 Blueprint，查看部署日誌，取得 Render 實際核發的 HTTPS 網址。
5. 使用無痕視窗開啟網址，應出現 Basic Auth；帳號 owner，密碼為自行設定值。未授權不得看到出生資料表單。
## 驗收
- /health 回傳 ok（公開、無個資）；根路徑未登入回傳401。
- 已登入後先以合成生日2000-01-01、12:00、臺北及指定日期測試，確認五領域及星象依據。
- 測未知時間；AI 選項應不可見；檢查部署日誌不含出生資料或密碼。
- 手機瀏覽器確認表單、報告、文字與引用連結；可加入主畫面，但尚非完整 PWA。
## 限制
免費主機閒置15分鐘休眠、重新啟動約一分鐘；記憶體限流及AI每日次數會重置。Basic Auth 無獨立登出機制，可關閉無痕視窗；不要共用密碼。Render 屬外部主機，會處理提交的出生資料及連線中繼資料；不保證平台不留任何紀錄。正式上線前仍需資安及授權審查。AI 未實際呼叫；若日後啟用，於 Render Environment 設定 OPENAI_API_KEY 及 AI_ENABLED=1，重新部署後逐次勾選。不得將金鑰貼入 GitHub 或聊天。
## 來源
https://render.com/docs/blueprint-spec
https://render.com/docs/infrastructure-as-code
https://render.com/docs/free
https://render.com/docs/web-services

## v0.2.4 決策更新（取代前述私人模式預設）
使用者已同意公開免登入模板模式。Blueprint 將 APP_PRIVATE 改為0，AI_ENABLED 維持0。已存在的 Render 服務若仍要求登入，請到 Environment 確認 APP_PRIVATE=0 並 Save and deploy。APP_PASSWORD 不再需要；可移除。APP_SECRET_KEY 可保留。公開模式不初始化付費 AI，獨立 AI 驗證入口尚未實作；若要啟用 AI 目前僅支援私人模式。公開網站可被他人使用，限流為共用單程序記憶體，重啟重置，並非完整防濫用。使用者出生資料仍傳至 Render 運算，不持久化。
