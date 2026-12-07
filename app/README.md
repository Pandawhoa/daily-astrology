# 網頁應用（本機 MVP）

從儲存庫根目錄執行：

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app:create_app run --host 127.0.0.1 --port 8000
```

瀏覽 http://127.0.0.1:8000 。Python 3.12 已於 CI 驗證。使用本機模板，不需要 AI 金鑰；不持久化出生資料。不開啟 debug，不對外公開開發伺服器。

城市選單含13個臺灣常用地點，座標為近似市中心，非精確出生地，未逐筆外部查核；其他地點可手動輸入經緯度及 IANA 時區。歷史時區由 zoneinfo 處理。頁面採響應式 CSS，尚未實機瀏覽器或手機視覺驗證。

CI Run #27：27項單元、7項整合測試通過（含4項網頁 HTTP 測試）。正式部署、安全性、AI API、全球城市資料與精確事件仍待強化。

## v0.2.2
報告各領域可連至星象依據；詳細資料以報告時區呈現代表時間、精確相位估計、順逆行及入出相狀態。未知出生時間不顯示虛構精確相位。預設運勢日期採臺北時區，其他時區可手動指定。
