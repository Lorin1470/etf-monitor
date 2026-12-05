# 組員 C｜LINE 通知

你負責通知文字、收件設定及與後端接上 LINE 的規劃。分工仍依 [小組草案](../TEAM_ROLES.md)。

## 老師教到哪裡，專題接著做什麼

先看 [老師的 LINE Messaging API 申請教學](https://www.youtube.com/watch?v=PwzHu2BW7pg)。看完先確認自己找得到「LINE 官方帳號」和「Messaging API 頻道」。官方帳號是手機上會看到的發訊者，頻道則是讓程式能透過官方帳號發訊息的設定。

專題還需要接起這段流程：

```mermaid
flowchart LR
    A["後端發現 0050 符合條件"] --> B["用價格、日期、原因組成文字"]
    B --> C["用 LINE Messaging API 主動推播"]
    C --> D["手機收到通知"]
```

網頁已經可以預覽到價訊息，可以先用它看想呈現的內容。正式的 LINE 發送目前還在規劃。

## 第一次可以從這裡開始

打開 [展示網站](https://0050.minerdog.qzz.io/)，點「開啟模擬行情」。把價格從 100 元拉到 98 元，就能看到通知預覽，再拉回 100 元看看畫面變化。可以先想想收到通知時，自己最想先看到價格、日期，還是觸發原因。

> 【測試】0050 元大台灣50
>
> 範例收盤價：98.00 元
>
> 觸發原因：收盤價達到設定的 98 元門檻。

這一步做完，就知道專題想送出的通知長什麼樣子。可以直接試著改預覽文字，或等測試帳號準備好再試 LINE。

## 在本機試通知文字

在 `team/c-line` 可以直接試通知文字或已確認的模擬行為。改網頁預覽前可從 [app.js](../../frontend/app.js) 找到目前顯示的通知，改完 [請 Agent 開本機預覽](../DEVELOPMENT_GUIDE.md#請-agent-開啟本機預覽)。

| 在 [本機模擬行情頁](http://localhost:8080/demo.html) 做什麼 | 應看到什麼 |
| --- | --- |
| 把滑桿放在 100 元 | 顯示「等待到價」 |
| 把滑桿拉到 98 元 | 顯示到價通知預覽，可核對剛改的文字 |
| 拉回 100 元 | 再次顯示「等待到價」 |

這是在瀏覽器驗證預覽和觸發結果。可以用下一節確認手機是否真的收到。想嘗試不同文案，可以 [先存一版，再比較或撤回](../DEVELOPMENT_GUIDE.md#想換回上一版時)。

## 有測試帳號後，試著只傳給自己

1. 若老師的影片畫面和你看到的不一樣，先到 **LINE Official Account Manager** 建立或開啟測試官方帳號，在設定啟用 **Messaging API**，再到 **LINE Developers Console** 找到對應頻道。若小組已有測試帳號，先確認你能使用該頻道。 [LINE 官方開通步驟](https://developers.line.biz/en/docs/messaging-api/getting-started/)
2. 用手機掃頻道 **Messaging API** 頁的 QR Code，加這個測試官方帳號為好友。在同一頻道的 **Basic settings → Your user ID** 找自己的測試收件人 ID。如果沒看到，確認 Business ID 已連結到自己的 LINE 帳號。 [LINE 官方說明：取得自己的 user ID](https://developers.line.biz/en/docs/messaging-api/getting-user-ids/)
3. 有測試權限後，可依 [LINE 的 Postman 圖文教學](https://developers.line.biz/en/tips/2026/11/12/messaging-api-postman/) 手動試一次 **Push message**。先只送一則固定文字，例如「【測試】ETF Monitor 已連線」，再打開手機聊天確認收到。這個測試只需要主動推播，可以先跳過 Webhook 和自動回覆。Token 和收件 ID 請在自己的測試工具或本機設定操作，避免貼到 OpenCode 聊天、GitHub 或截圖。

**如果顯示成功但手機沒有訊息**，先確認是否用同一個官方帳號的憑證、同一個頻道看到的 user ID，並確認手機已加該帳號為好友且沒有封鎖。LINE 有些情況會回傳成功，但收件人仍收不到。 [LINE 官方推播條件](https://developers.line.biz/en/reference/messaging-api/#send-push-message)

## 自己收得到後，再試專題資料

後端會把條件成立時的標的、日期、價格和觸發條件存成一筆事件。可以先請 Agent 用一筆假事件組出文字並顯示預覽，核對一個條件時看得懂、同時有多個條件時都看得到。等這段跑通，再和 A 決定程式從哪裡讀入事件、何時發送，以及同一筆事件怎麼避免重複通知。 [後端事件資料](../../backend/README.md#背景展示規則) · [LINE 整合目錄](../../line/README.md)

## 用 OpenCode 幫忙

跟著 [OpenCode Desktop 新手教學](../OPENCODE_GUIDE.md) 開啟專案，像跟隊友說話就好。

**貼到 OpenCode**

```text
我是組員 C。請在我的工作分支把模擬到價通知改成「0050 到價提醒」開頭，保留目前價格。改完幫我開本機模擬頁，確認 100 元在等待、98 元會出現新文字。
```


如果已完成手機收件測試，也可以請 Agent 先幫你讀專題資料：

```text
我是組員 C。我已用測試帳號確認手機收得到訊息。請看後端的事件說明，用一筆假的 0050 事件示範通知文字。先在聊天中顯示，先別改檔或發 LINE。
```
