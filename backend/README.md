# 後端

暫定由組員 A 負責。這裡預計放置行情取得與檢查、交易日及交易時間判斷、歷史行情與通知設定的存取、定時檢查，以及網頁所需的後端處理。行情來源應可替換，並保留支援其他 ETF 的空間。

[通知策略目錄](strategies/README.md)保留給條件判斷。暫定使用 Python、FastAPI 與 SQLite，實際選型及排程方式待討論。


## 收盤行情與策略介面

目前沿用 Python 標準函式庫及 SQLite。執行 `python3 backend/server.py` 時，服務在 8000 埠，背景程序約每半小時更新行情。第一次啟動逐月載入資料，舊資料保存在資料庫。可用 `ETF_MONITOR_DB` 指定儲存位置，VM 上應使用服務帳號可寫入的持久目錄。

`GET /api/market` 回傳最新收盤行情、歷史資料及行情是否具備發送資格。查詢可帶 `target`（到價）、`days` 與 `below`（均線天數及低於均線百分比）、`drop`（單日跌幅百分比）。省略某策略的參數便停用該策略。策略回傳 `matched` 為 `null` 時，`reason` 說明無法判斷的原因。個人設定目前儲存在瀏覽器，API 不寫入共用通知設定。

行情來自[臺灣證券交易所個股日成交資訊](https://www.twse.com.tw/zh/trading/historical/stock-day.html)。歷史使用原始收盤價。價格差與證交所漲跌價差不一致時，相關策略暫停判斷。均線區間含有基準變動時暫停判斷，待確認復權規則。過期行情可用於檢視歷史，正式發送須另檢查 `eligibleForNotification`，並由 LINE 通知端處理去重及冷卻時間。
