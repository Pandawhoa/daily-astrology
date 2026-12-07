# 天文與程式驗證紀錄
2026-12-07｜v0.1.7
## 實際 GitHub Actions
- Run #1：23 項單元測試全數通過。https://github.com/Pandawhoa/daily-astrology/actions/runs/47757570956
- Run #4：23 項單元測試及 2 項 Astronomy Engine 整合測試全數通過。https://github.com/Pandawhoa/daily-astrology/actions/runs/47757729913
- 使用 Python 3.12、Astronomy Engine 2.1.19（MIT，https://pypi.org/project/astronomy-engine/）。
## 獨立星曆比對
以本機既有 Swiss Ephemeris 2.10.03、FLG_MOSEPH、地心熱帶黃道、整宮制 W 產生三組合成日期及地點數值；僅將數值測試資料提交，未引入 Swiss Ephemeris 依賴。測試位於 integration_tests/test_astronomy.py。
30 個天體黃經及 6 個 ASC/MC 角點共36項，全部小於自訂門檻0.1度；最大差異0.003424度（2026-12-07 海王星）。真實星曆至本機模板報告整合測試亦通過。
## 限制
三組樣本非完整精度保證；未測全年代、極區、逆行速度及精確相位時間。逐時取樣仍可能錯過峰值。未知出生時間尚未實作；尚無正式 UI 或真實 AI API。占星象徵不具科學預測效度。

## v0.2.0 網頁 MVP
Run #27（https://github.com/Pandawhoa/daily-astrology/actions/runs/47759669378）：27項單元及7項整合測試通過。四項網頁測試為首頁、已知出生時間、未知出生時間、無效時區；使用 Flask test client，不是實際瀏覽器或手機視覺測試。

## v0.2.3
Run #53 https://github.com/Pandawhoa/daily-astrology/actions/runs/47761506784 日誌確認29項單元、16項整合測試通過。未實測 Render 或真實 API。
