# 行運規則設計 v0.1
2026-12-07｜初稿
## 覆蓋範圍
行運天體10 × 本命天體10 × 相位5 = 500；ASC、MC 各50，共600。規則 ID 為 transit_id.natal_id.aspect_id，方向不得互換。
## 組合式規則
先以 planets.json 與 aspects.json 建立通用語意，再對23組有特定主題的行星/星盤點配對覆寫 theme、support、challenge。每組覆寫涵蓋五相位，共115筆；其餘485筆採通用組合。相位語意仍獨立保留，不能將同一配對五種相位視為逐條專屬文獻解讀。
每筆保留 interpretation、aspect_action、aspect_caution、natal_action。AI 應結合欄位而非只複述 theme；不得添加未計算星象。ASC/MC 未知時不得選用 angle_rules。
## 例
mars.moon.square：行動衝動與情緒需求；先辨識感受再行動；摩擦時分段處理。jupiter.sun.trine：成長機會與自我目標；辨識符合方向的機會，避免把自信等同能力。
## 限制
本次以既有專案知識庫為基礎，未新查核外部占星文獻；所有規則為工程語意初稿，非600條獨立占星學定論。未設定吉凶及數值權重；scoring_status=pending。須逐步審查高優先配對，避免通用語意重複。
## 驗證
提交前檢查數量及唯一 ID；提交後重新讀取 JSON，檢查完整笛卡兒積、ID 一致性、組合類型及必要文字欄位。JavaScript 檢查通過，Python 測試尚未執行。
