# AI API 與部署方案評估
2026-12-07｜決策提案，尚未開通服務
## AI
候選 OpenAI GPT-5.4 mini，官方標準單價每百萬輸入0.75美元、輸出4.50美元。假設每份4000輸入、2000計費輸出，每份0.012美元，30份0.36美元。此為情境估算，未量測實際 token 或重試；不含稅與最低儲值。Gemini 部分免費方案內容可用於改善產品，付費方案政策不同；尚未完成模型品質比較，不指定 Gemini 模型。
OpenAI API 預設不訓練，濫用監控一般最多30天，依法等例外可能更長。即使不傳出生原始資料，衍生星象仍可能具識別風險；須使用者明確啟用外部 AI。
## 主機
Render Free 閒置15分鐘休眠；Starter 7美元/月起。Railway Hobby 5美元/月起，超額資源另外計費。本機無額外主機費。建議先 Render Free 私人測試，並保留本機模板。
## 發布前必要條件
HTTPS、存取驗證、CSRF/請求大小與頻率限制、服務端金鑰、無出生資料日誌、禁止公開除錯、正式 WSGI、錯誤備援。費用控制：預設關閉 AI；明確啟用才呼叫；限制輸入與輸出 token、逾時、限制重試，按日用量上限。若採快取須隔離使用者、版本化及可刪除，初版不持久化出生資料或報告。服務商預算告警不可當作硬性停用。部署前確認平台條款與專案授權。
## 待使用者決定
是否接受 Render 免費私人測試，以及是否開通付費 OpenAI API（可先只使用本機模板）。未建立帳號、未部署、未呼叫 API、未產生費用。
## 官方來源
- https://developers.openai.com/api/docs/pricing
- https://developers.openai.com/api/docs/models/gpt-5.4-mini
- https://developers.openai.com/api/docs/guides/your-data
- https://ai.google.dev/gemini-api/docs/pricing/
- https://render.com/docs/free
- https://render.com/hosting/flask
- https://docs.railway.com/pricing/plans

## 決策確認
使用者已同意 Render Free 私人測試及預留 OpenAI API、預設關閉；先完成安全與部署準備。見 docs/13_render_deployment.md。尚未授權任何付費服務。

## 後續決策
使用者同意取消一般運勢登入，改為公開模板模式；付費 AI 在公開模式由伺服器端停用。獨立 AI 驗證尚待開發。
