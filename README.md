# ETF Monitor｜0050 收盤監控

這是五人小組的期末專題。網站可以看 0050 的收盤價與歷史走勢，也可以試算到價、均線和單日跌幅。正式 LINE 推播與通知歷史仍待整合。

## 從這裡開始

### 1. 先看網站現在的樣子

[開啟展示網站](https://0050.minerdog.qzz.io/)。首頁有近 60 個交易日的走勢和「儲存並檢查條件」。點「開啟模擬行情」，把價格從 100 元拉到 98 元，就能看到到價通知預覽。這一步用瀏覽器就能完成。

### 2. 想動手時，再開 OpenCode

安裝 **OpenCode Desktop**，在模型清單選 **DeepSeek V4.1 Flash Free**。可以直接請 Agent 幫你裝 Git、下載這個倉庫，再從 OpenCode 打開下載好的 `etf-monitor` 資料夾。倉庫是公開的，閱讀和下載都可以先跳過 GitHub 登入。第一次要上傳時，再用瀏覽器登入並接受小組邀請。

- **想看操作畫面**：[點這裡看圖解手冊（PDF）](docs/OPENCODE_GUIDE.pdf)。建議在 GitHub 預覽頁右上點下載圖示（Download raw file），存到電腦後再開啟。
- [MD 版｜複製指令更方便](docs/OPENCODE_GUIDE.md)

### 3. 找到自己的手冊

第一次可以只做到這一步。打開 `etf-monitor` 資料夾後，複製下面這句貼到 OpenCode，把 B 換成自己的組員代號。

```text
我是組員 B，請幫我找到我的手冊，先別改檔。
```

如果 Agent 回覆了對應的手冊路徑，例如 `docs/team/B.md`，你就開對專案了。可以先去看手冊，等想動手時再往下。



目前先由 A～C 推進。D、E 等有可試用的版本後，再接手測試和展示。

| 組員 | 可以從哪裡看起 | 工作分支 |
| --- | --- | --- |
| A | [後端與整合](backend/README.md) | `team/a-maintainer` |
| B | 看首頁配色、字體和版面，挑一個想試的區塊。[網頁美術手冊](docs/team/B.md) | `team/b-frontend` |
| C | 看模擬通知的文字與出現時機。[LINE 通知手冊](docs/team/C.md) | `team/c-line` |
| D | 等可試用版本，再看 [測試與操作手冊](docs/team/D.md)。 | `team/d-testing` |
| E | 等可試用版本，再看 [報告與展示手冊](docs/team/E.md)。 | `team/e-presentation` |

在 OpenCode 裡說「我是組員 B，請切到我的工作分支」，再把 B 換成自己的代號。分支是自己的一份工作版本。想先讀資料時可以留在 `main`，要改檔時用自己的分支。

### 4. 改一小段，馬上看結果

可以直接告訴 Agent 想改哪個地方。改完請它開本機預覽，再從瀏覽器看。B 看 [本機首頁](http://localhost:8080/)，可調整視窗寬度看手機版。C 看 [本機模擬頁](http://localhost:8080/demo.html)，可把價格從 100 拉到 98 元核對新文字。改了網頁後重新整理即可。

自己的分支可以放心試。Git 能找回已提交的版本。想換回去時，先讓 Agent 顯示差異，再說要撤回哪一段。

[照著做：啟動本機預覽、驗證、換回上一版](docs/DEVELOPMENT_GUIDE.md)

### 5. 完成一小段，就讓 Agent 上傳

一小段是能單獨看出成果的改動，例如一個區塊的新樣式或一則能在模擬頁看到的通知。每段驗證通過後，Agent 會先存成一筆 Git 提交，再推到你的工作分支。想先自己看，可以直接說「這次先留本機」。

B 推送到 `team/b-frontend` 後，等 Cloudflare Pages 部署完成，再重新整理 [0050test 線上預覽](https://0050test.minerdog.qzz.io/)。隊友可用同一個網址檢查新版，也可以開 [模擬行情](https://0050test.minerdog.qzz.io/demo.html)。

第一次上傳前完成 GitHub 登入與協作者邀請。要請隊友審查時，可以請 Agent 開一份草稿合併申請，讓隊友查看修改內容。

[照著做：第一次登入、推送與請隊友審查](docs/OPENCODE_GUIDE.md#5-完成一小段就讓-agent-上傳)

## 需要時再查

| 想找的資料 | 文件 |
| --- | --- |
| 小組分工與交接 | [分工表](docs/TEAM_ROLES.md) · [協作方式](CONTRIBUTING.md) |
| 專題範圍與目前進度 | [專案規劃](docs/PROJECT_PLAN.md) · [需求](docs/REQUIREMENTS.md) · [決策](docs/DECISIONS.md) · [待辦](docs/TODO.md) · [開發路線](docs/ROADMAP.md) |
| 程式與部署 | [架構](docs/ARCHITECTURE.md) · [後端](backend/README.md) · [前端](frontend/README.md) · [LINE](line/README.md) · [測試](tests/README.md) · [部署](deployment/README.md) |
| 給 OpenCode 等 Agent 的專案指引 | [AGENTS.md](AGENTS.md) |
