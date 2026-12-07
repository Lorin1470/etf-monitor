# LINE 通知

組員 C 負責 LINE 官方帳號、訊息設計、通知發送與測試，並與組員 A 討論後端傳遞的通知內容。

[notify.py](notify.py) 讀取 SQLite `signals` 的條件事件，組成通知文字後呼叫 LINE Messaging API 的 push 端點。同一標的同一天只送一次，發送紀錄寫在 `line_deliveries`。

## 通知文字

```
【測試】0050 條件提醒

2026-12-04 收盤 96.80 元（門檻 98.00 元，單日 −2.32%）

觸發條件：到價、單日跌幅
```

- 標題固定「條件提醒」，不論觸發幾種條件；正式上線前把 `notify.py` 的 `PREFIX` 由 `【測試】` 改掉。
- 價格後面帶門檻，門檻來自背景規則檔的 `target`。沒有規則或未設定時省略。
- 只有觸發單日跌幅時才加漲跌幅，前一日收盤由 `bars` 表取得；其他情況不加。
- 觸發條件固定照「到價、均線、單日跌幅」排列，與 `backend/strategies/evaluate.py` 一致。

## 憑證與設定

憑證只從環境變數讀取，不要寫進檔案、聊天或提交紀錄。

| 變數 | 必填 | 說明 |
| --- | --- | --- |
| `LINE_CHANNEL_ACCESS_TOKEN` | 發送時必填 | 頻道的 Channel access token |
| `LINE_TO` | 發送時必填 | 收件人 user ID，測試階段只填自己 |
| `ETF_MONITOR_DB` | 否 | SQLite 路徑，預設 `etf-monitor.sqlite3` |
| `ETF_MONITOR_RULES` | 否 | 背景規則 JSON，用來取得到價門檻 |
| `LINE_API_ENDPOINT` | 否 | 覆寫推播端點，預設 LINE 官方 push API |

PowerShell 範例（只存在目前視窗）：

```powershell
$env:LINE_CHANNEL_ACCESS_TOKEN = "..."
$env:LINE_TO = "U..."
```

## 用法

先看要送出的內容，不會呼叫 LINE：

```text
python3 line/notify.py --dry-run
```

確認文字後實際發送：

```text
python3 line/notify.py
```

Windows 沒有 `python3` 指令時改用 `py -3` 或 `python`。

| 參數 | 作用 |
| --- | --- |
| `--dry-run` | 只印出訊息，不呼叫 LINE |
| `--date YYYY-MM-DD` | 只處理指定交易日 |
| `--force` | 忽略發送紀錄重送同日事件，僅供測試 |
| `--db`、`--rules` | 指定資料庫與規則檔，預設讀環境變數 |

## 去重與失敗

- 成功送出後才寫入 `line_deliveries`，主鍵為 `(symbol, day)`。
- 發送失敗（額度用完、Token 失效、網路中斷）不會寫入紀錄，下次執行會在同一事件上重試，並印出 LINE 回應的狀態碼與訊息。
- 目前一次執行只重試一次，沒有重試間隔與冷卻時間。

## 尚未處理

- 冷卻時間、每日或每月訊息額度、多收件人與群組。
- VM 上的排程：目前需要手動執行，或由排程器在行情檢查後呼叫。
- 正式上線前的 `【測試】` 標記切換與發送歷史查詢介面。
- LINE 推播需要對外連線，VM 若只開放 IPv6 或走 Cloudflare Tunnel，須確認對外 HTTPS 可用。

## 測試

```text
python3 -m unittest discover -s tests -v
```

`tests/test_line_notify.py` 覆蓋文字組成、門檻與跌幅的取捨、條件排序、去重與失敗重試。實際推播需自備憑證，未納入自動測試。

## 部署到 VM

VM 上的安裝步驟、systemd unit 與憑證檔位置（由組員 A 執行）見 [deployment/line](../deployment/line/README.md)。預設不安裝排程，只提供手動執行。
