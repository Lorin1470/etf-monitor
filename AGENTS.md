# Coding Agent 工作指引

所有 Coding Agent 均適用。使用繁體中文與組員溝通及撰寫文件。

## 接到任務時

1. 先讀 [README](README.md)、[協作規範](CONTRIBUTING.md)、[需求](docs/REQUIREMENTS.md)、[決策紀錄](docs/DECISIONS.md)及任務目錄的 README。依下表定位程式和對應組員手冊。
2. 確認工作分支、既有變更和本次範圍。保留組員已有的變更，只修改本次任務的檔案。跨組員責任範圍先確認。
3. 預設只做規劃與文件協作。倉庫已有可運作的版本，新增或修改功能仍須使用者明確要求。需求尚未確認時，提出具體問題，等待確認後才實作對應行為。
4. 沿用現有架構與依賴。優先採免費、簡單且容易維護的做法。不得擅自新增依賴或變更架構、部署正式環境、合併別人的修改或直接推送至 `main`。
5. 密碼、API 金鑰、LINE Token、私人收件人資料不得提交或貼進範例與交付紀錄。

| 暫定角色 | 任務入口 |
| --- | --- |
| A 後端、策略、部署 | [backend](backend/README.md)、[策略](backend/strategies/README.md)、[deployment](deployment/README.md) |
| [B](docs/team/B.md) 網頁介面 | [frontend](frontend/README.md) |
| [C](docs/team/C.md) LINE | [line](line/README.md)、[後端事件契約](backend/README.md#背景展示規則) |
| [D](docs/team/D.md) 測試、說明 | [tests](tests/README.md)、[需求](docs/REQUIREMENTS.md) |
| [E](docs/team/E.md) 報告、簡報 | [專案規劃](docs/PROJECT_PLAN.md)、[決策紀錄](docs/DECISIONS.md) |

## 現行程式的入口

- [backend/server.py](backend/server.py) 是 Python 標準函式庫 HTTP 服務。`GET /api/market` 讀取收盤資料與策略結果，`GET /api/demo/quote` 回傳模擬行情及到價預覽。[market.py](backend/market.py) 處理證交所行情與 SQLite，[evaluate.py](backend/strategies/evaluate.py) 判斷三種策略。
- [monitor.py](backend/monitor.py) 在有效行情下評估 VM 的背景展示規則，並把合併事件寫入 SQLite `signals`。修改事件結構前與 A、C 確認。LINE 發送、重試與歷史仍待整合。
- [index.html](frontend/index.html) 與 [monitor.js](frontend/monitor.js) 是收盤與瀏覽器試算頁。[demo.html](frontend/demo.html) 與 [app.js](frontend/app.js) 是獨立模擬頁。
- 本機從倉庫根目錄分兩個終端機執行 `python3 backend/server.py` 和 `python3 -m http.server 8080 --bind 127.0.0.1 --directory frontend`。瀏覽器開 `http://localhost:8080`。Windows 可將 `python3` 換成 `py -3`。環境與排錯見 [本機操作](docs/DEVELOPMENT_GUIDE.md#在自己電腦開網站)。

## 驗證與回報

- 文件變更檢查本機相對連結、操作步驟與現況是否相符，執行 `git diff --check`。
- 功能變更執行 `python3 -m unittest discover -s tests -v`，再依範圍驗證瀏覽器操作或 API。驗證正式發送或部署前先取得授權。
- 交付時列出修改內容、實際跑過的檢查與結果、尚未解決或待確認的事項。未執行的測試須如實標註。
