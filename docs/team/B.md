# 組員 B｜網頁美術與視覺設計

你負責配色、字體、間距和版面，讓首頁的價格、走勢圖和條件區塊有一致的視覺風格。A 負責行情、按鈕行為和通知邏輯。分工仍依 [小組草案](../TEAM_ROLES.md)。

## 可以從首頁看看

打開 [展示網站](https://0050.minerdog.qzz.io/)，看一下收盤價、走勢圖和通知條件現在怎麼排列。如果一時想不到從哪裡開始，可以只看「最新收盤價」區塊，想想希望它是看起來簡潔的資訊卡，還是像行情看板一樣強調數字。

有喜歡的配色、字體或版面，可以直接描述，也可以用截圖或參考圖說明。有想試的樣子，就在自己的工作分支調整一小塊。像是先換收盤價區塊的字體和間距，再看整體搭不搭。

## 改完馬上看自己的版本

1. 依 [OpenCode 教學](../OPENCODE_GUIDE.md) 請 Agent 切到 `team/b-frontend`。改完可直接 [請 Agent 開本機預覽](../DEVELOPMENT_GUIDE.md#請-agent-開啟本機預覽)。
2. 首頁從 [index.html](../../frontend/index.html) 開始，模擬頁從 [demo.html](../../frontend/demo.html) 開始。請 Agent 依你確認的設計調整相關樣式。若發現設計需要改功能，把問題交給 A。
3. 在瀏覽器開 [本機首頁](http://localhost:8080/)，改完存檔後重新整理。把視窗拉寬和縮窄各看一次，確認價格文字、圖表和按鈕沒有跑出畫面。想比較兩個版本時，可先存一筆 Git 紀錄，再 [請 Agent 比對或撤回](../DEVELOPMENT_GUIDE.md#想換回上一版時)。
4. 本機確認後，請 Agent 提交並推送到 `team/b-frontend`。等 Cloudflare Pages 部署完成，再開 [0050test 線上預覽](https://0050test.minerdog.qzz.io/) 或 [線上模擬頁](https://0050test.minerdog.qzz.io/demo.html)。隊友可以用同一個網址看新版，這一步不用先合併主線。沒看到新版時，參考 [線上預覽步驟](../DEVELOPMENT_GUIDE.md#查看-b-分支的線上預覽)。

## 用 OpenCode 幫忙

跟著 [OpenCode Desktop 新手教學](../OPENCODE_GUIDE.md) 開啟專案，像跟隊友說話就好。

**貼到 OpenCode**

```text
我是組員 B。請在我的工作分支把首頁收盤價的字放大，日期用淡一點的顏色。只改樣式。改完幫我開本機預覽，告訴我去哪個網址看。
```
