# ETF Monitor｜0050 收盤監控

這是五人小組的期末專題。網站可查看 0050 元大台灣50 的收盤價與歷史走勢，並試算到價、均線和單日跌幅三種條件。LINE 正式推播與通知歷史仍待整合。 [開啟展示網站](https://0050.minerdog.qzz.io/)

## 第一次來，從這裡開始

1. 從下表開啟自己的手冊，先做「第一次操作」。
2. 需要修改倉庫檔案時，跟著 [GitHub Desktop 圖解教學](docs/DEVELOPMENT_GUIDE.md) 操作。
3. 第一次用 AI 協作，照 [OpenCode Desktop 新手教學](docs/OPENCODE_GUIDE.md) 安裝、選免費模型、開啟倉庫並試改一份文件。Agent 會從 [AGENTS.md](AGENTS.md) 讀取專案指引。

| 組員 | 你的手冊 | 第一件事 |
| --- | --- | --- |
| B | [網頁介面](docs/team/B.md) | 看電腦和手機版面，挑一個操作問題 |
| C | [LINE 通知](docs/team/C.md) | 用模擬行情看通知預覽，整理訊息草稿 |
| D | [功能測試與文件](docs/team/D.md) | 依案例測試 98 元門檻，記下結果 |
| E | [報告與簡報](docs/team/E.md) | 向 A～D 收集成果，排出展示順序 |

分工沿用 [五人分工草案](docs/TEAM_ROLES.md)。實際負責人與交接範圍請全組確認。

## 現在可以試什麼

- 首頁可看收盤行情、近 60 個交易日走勢，並用「儲存並檢查條件」試算。設定存在目前的瀏覽器。
- 點「開啟模擬行情」，把價格從 100 元拉到 98 元，可以看到到價通知**預覽**。
- 虛擬機有獨立的背景展示規則，符合條件時儲存事件。LINE 正式發送、通知歷史與正式切換流程仍待整合。

## 其他文件

| 想查的事 | 到哪裡看 |
| --- | --- |
| 專題目標、老師要求、驗收範圍 | [專案規劃](docs/PROJECT_PLAN.md) · [需求](docs/REQUIREMENTS.md) |
| 已決定什麼、還有哪些問題 | [決策紀錄](docs/DECISIONS.md) · [待辦](docs/TODO.md) · [開發路線](docs/ROADMAP.md) |
| 程式放在哪裡 | [架構](docs/ARCHITECTURE.md) · [後端](backend/README.md) · [前端](frontend/README.md) · [LINE](line/README.md) · [測試](tests/README.md) · [部署](deployment/README.md) |
| 如何交付修改 | [協作規範](CONTRIBUTING.md) · [GitHub Desktop 圖解教學](docs/DEVELOPMENT_GUIDE.md) |
