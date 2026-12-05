# ETF Monitor

ETF Monitor 是一個 ETF 價格監控與 LINE 自動通知系統的課程期末專題，目前已開始開發可用的 0050 收盤監控網站。首期支援 0050 元大台灣50，目標是讓長期指數投資者減少手動查看股價的時間。本專題不提供買賣建議、不預測市場，也不執行自動交易。

公開網站已部署，可在 [0050.minerdog.qzz.io](https://0050.minerdog.qzz.io/) 查看。依[啟動說明](deployment/cloud/README.md)分別啟動前後端，可查詢證交所的歷史與最新收盤價，並檢查三種策略。設定儲存在目前瀏覽器。

## 預計功能

- 在網頁查看 0050 的最新可用價格、漲跌幅、歷史走勢及資料更新時間。
- 依使用者設定發送到價、均線及單日跌幅通知。三種策略可獨立開關。
- 透過 LINE 推播，規劃避免重複通知、冷卻時間、多條件合併及通知歷史。
- 提供模擬行情及通知測試，方便期末展示。
- 規劃本地及 Google Cloud 兩種 Linux 虛擬機環境，保留日後擴充其他 ETF 的空間。

## 課程要求

期末專題須包含網頁／API、虛擬機及 LINE 推播。暫定以網頁滿足第一項，暫無公開 API 的開發規劃。是否符合要求，以及老師是否接受雲端虛擬機，均待確認。

## 文件索引

| 文件 | 內容 |
| --- | --- |
| [專案規劃](docs/PROJECT_PLAN.md) | 目標、範圍與展示構想 |
| [需求](docs/REQUIREMENTS.md) | 課程要求、功能與驗收重點 |
| [初步架構](docs/ARCHITECTURE.md) | 行情、策略、通知與部署流程 |
| [組員分工](docs/TEAM_ROLES.md) | 五位組員的暫定工作 |
| [開發路線](docs/ROADMAP.md) | 階段、優先順序與完成條件 |
| [開發入門](docs/DEVELOPMENT_GUIDE.md) | GitHub Desktop 與 Coding Agent 操作 |
| [決策紀錄](docs/DECISIONS.md) | 已確認、暫定與待確認事項 |
| [待辦與進度](docs/TODO.md) | 規劃及後續開發待辦 |
| [協作規範](CONTRIBUTING.md) | 分支、提交與審查流程 |
| [Coding Agent 規範](AGENTS.md) | 所有 Coding Agent 必須遵守的規則 |

目錄用途見 [後端](backend/README.md)、[通知策略](backend/strategies/README.md)、[前端](frontend/README.md)、[LINE 通知](line/README.md)、[部署](deployment/README.md)及[測試](tests/README.md)。目錄結構可在正式開發前由組員討論調整。
