# 後端

暫定由組員 A 負責。這裡預計放置行情取得與檢查、交易日及交易時間判斷、歷史行情與通知設定的存取、定時檢查，以及網頁所需的後端處理。行情來源應可替換，並保留支援其他 ETF 的空間。

[通知策略目錄](strategies/README.md)保留給條件判斷。暫定使用 Python、FastAPI 與 SQLite，實際選型及排程方式待討論。


## 收盤行情與策略介面

目前沿用 Python 標準函式庫及 SQLite。執行 `python3 backend/server.py` 時，服務在 8000 埠，背景程序約每半小時更新行情。第一次啟動逐月載入資料，舊資料保存在資料庫。可用 `ETF_MONITOR_DB` 指定儲存位置，VM 上應使用服務帳號可寫入的持久目錄。

`GET /api/market` 回傳最新收盤行情、歷史資料及行情是否具備發送資格。查詢可帶 `target`（到價）、`days` 與 `below`（均線天數及低於均線百分比）、`drop`（單日跌幅百分比）。省略某策略的參數便停用該策略。策略回傳 `matched` 為 `null` 時，`reason` 說明無法判斷的原因。個人設定目前儲存在瀏覽器，API 不寫入共用通知設定。

行情來自[臺灣證券交易所個股日成交資訊](https://www.twse.com.tw/zh/trading/historical/stock-day.html)。歷史使用原始收盤價。價格差與證交所漲跌價差不一致時，相關策略暫停判斷。均線區間含有基準變動時暫停判斷，待確認復權規則。過期行情可用於檢視歷史，正式發送須另檢查 `eligibleForNotification`，並由 LINE 通知端處理去重及冷卻時間。


## 背景展示規則

組員 A 在 VM 編輯 `/etc/etf-monitor-rules.json`。它使用與行情 API 相同的參數名稱。部署時先設為 98 元、20 日均線與 2% 跌幅，可由管理者調整。省略某策略的參數可停用它，寫入 `{}` 可停用全部背景規則。儲存後下一輪行情檢查即會讀取。網頁個人試算仍儲存在各自的瀏覽器。

背景監控僅處理台北時間當天收盤、近期更新且價格基準可比較的行情。同一交易日成立的條件合成一筆事件，寫入 SQLite 的 `signals` 表。主鍵為 `(symbol, day)`，`payload` 含 `symbol`、`date`、`price`、`conditions` 與 `evaluatedAt`。組員 C 可在 VM 讀取事件並接上 LINE 發送、失敗重試及發送歷史。
