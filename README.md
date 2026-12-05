# ETF Monitor｜0050 收盤監控

這是五人小組的期末專題。網站可查看 0050 元大台灣50 的收盤價與歷史走勢，並試算到價、均線和單日跌幅三種條件。LINE 正式推播與通知歷史仍待整合。 [開啟展示網站](https://0050.minerdog.qzz.io/)

## 第一次來，從這裡開始

目前先讓 A～C 把網站、視覺和 LINE 通知的方向接起來。想了解怎麼開始，可以從自己的手冊看看現有畫面和範例。

- B 可以從首頁選一個想調整的畫面，聊聊喜歡的配色或版面。 [網頁美術手冊](docs/team/B.md)
- C 可以先看看網頁上的通知預覽，了解 LINE 之後要接在哪裡。 [LINE 通知手冊](docs/team/C.md)

D、E 等 A～C 的成果有可試用的版本後，再接手測試和展示。想把專案開進 OpenCode 時，可參考 [OpenCode Desktop 新手教學](docs/OPENCODE_GUIDE.md)。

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
| 如何交付修改 | [協作規範](CONTRIBUTING.md) · [OpenCode Desktop 新手教學](docs/OPENCODE_GUIDE.md) |
