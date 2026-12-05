# 第一次用 OpenCode Desktop 做小組作業

你會用 **GitHub Desktop** 下載專案、開分支和交作業，再用 **OpenCode Desktop** 看懂或修改電腦裡的專案檔案。Git 是兩者會用到的版本管理工具。你可以像跟隊友說話一樣描述工作。

```mermaid
flowchart LR
    A["安裝 OpenCode 和 GitHub Desktop"] --> B["確認 Git 可用"]
    B --> C["下載專案並建立工作分支"]
    C --> D["在 OpenCode 開啟該資料夾"]
    D --> E["請 Agent 先讀，再做一項小修改"]
    E --> F["回 GitHub Desktop 查看差異"]
    F --> G["提交並上傳自己的分支"]
```

## 1. 安裝 OpenCode，選免費模型

1. 到 [OpenCode Desktop 官網](https://opencode.ai/desktop)，依自己的作業系統下載並安裝。Windows 如果不確定要選 x64 還是 ARM64，可以在「設定 → 系統 → 關於」查看系統類型。macOS 可以從「關於這台 Mac」查看晶片。
2. 打開 OpenCode Desktop，從首頁的專案開啟入口選一個自己可讀寫的資料夾。專案還沒下載時，可先用一個空的練習資料夾。選本機專案，讓 Agent 在你這台電腦上操作。
3. 開一個對話，點輸入框附近顯示的模型名稱或模型選擇器，搜尋 **DeepSeek V4.1 Flash Free**。確認完整名稱有 **Free**，再選取。每次開新對話可以看一下目前選的是哪個模型。
4. 如果找不到，先更新 OpenCode、重新開啟並查看模型清單。如果應用程式要求連接 OpenCode 帳號，從模型或供應商介面依指示辦理，完成後再回來找。免費供應可能調整。如果仍沒有這一款，先問小組要用哪個仍標示 **Free** 的模型。

官方將這款模型列為限時免費，模型 ID 是 `deepseek-v4.1-flash-free`。若畫面要求加值或訂閱，先確認選到的供應商與模型。 [OpenCode 繁中模型清單](https://opencode.ai/zht/docs/console/models/) · [模型選擇說明](https://opencode.ai/docs/models/)

## 2. 請 Agent 檢查並協助安裝 Git

1. 在 OpenCode 對話切到 **Build**，讓 Agent 可以執行安裝所需的系統工具。先說：「幫我看看這台電腦有沒有 Git，有的話告訴我版本。沒有的話，先告訴我你打算怎麼裝。」
2. Agent 通常會跑 `git --version`。看到 `git version …` 就可進下一步。如果找不到 Git，可以回：「可以，請用你剛說的官方方式幫我安裝，安裝後再檢查版本。」
3. 在 Windows，可以請 Agent 用 Windows 套件工具安裝 Git for Windows。若電腦沒有該工具或無法由 Agent 安裝，自己從 [Git for Windows 官方下載頁](https://git-scm.com/install/windows) 下載與電腦相符的安裝程式，按安裝畫面的指示完成。
4. 在 Mac，可以請 Agent 啟動 Apple 的命令列工具安裝，裡面含 Git。出現 Apple 安裝視窗時，由你本人點選安裝。 [macOS 安裝說明](https://git-scm.com/install/mac)
5. 若跳出權限詢問，先看它準備執行的操作是否與安裝 Git 有關，再允許該次操作。系統要求管理員確認時，你可以自己在系統視窗處理。密碼留在系統視窗。
6. 完成後如果 Agent 還是找不到 Git，先完全退出並重開 OpenCode Desktop，再請它重新查版本。

GitHub Desktop 可以操作自己的專案副本。即使它已能下載專案，仍可以用這一節確認 OpenCode 在系統中也叫得到 Git。

## 3. 下載專案並切到自己的分支

1. 接受 GitHub 的小組邀請。安裝 [GitHub Desktop](https://desktop.github.com/) 並用收到邀請的帳號登入。
2. 在 GitHub Desktop 選 **File → Clone Repository**，找 `Lorin1470/etf-monitor`。也可以到 **URL** 分頁貼上 `https://github.com/Lorin1470/etf-monitor`。選好 **Local Path**，按 **Clone**。
3. 已有本機副本的話，直接選那份。更新小組指定的基底分支，再從它開自己的工作分支。團隊已把教學合併的話，可以從更新後的 `main` 開分支。教學若仍在工作分支，先向組員確認這次應從哪個版本開始。
4. 在 GitHub Desktop 點 **Repository → Show in Finder**（Mac）或 **Show in Explorer**（Windows）。記下開啟的資料夾。稍後要讓兩個工具使用同一份檔案。 [下載、開分支與交付圖解](DEVELOPMENT_GUIDE.md)

## 4. 在 OpenCode 打開這份倉庫，先讀一次

1. 在 OpenCode 回到首頁，從開啟專案或新增專案的位置，選剛才 GitHub Desktop 打開的資料夾。挑最外層那個，裡面可以直接看到 `README.md`、`AGENTS.md`、`frontend` 和 `docs`。
2. 在該專案開一個新對話，確認模型是 **DeepSeek V4.1 Flash Free**。想先了解文件，可以切到 **Plan**。
3. 像平常說話就好。例如：「先看這個專案的 README 和 AGENTS.md。我是組員 D，幫我找我該看的手冊，告訴我第一個要做什麼，先別改檔案。」
4. 確認回覆能指出 `docs/team/D.md`（或你的 B、C、E 手冊）和裡面的第一項工作。若它說找不到，先檢查專案是不是選成下載資料夾、空白練習資料夾或專案的子資料夾，再確認目前分支是否包含這些文件。

OpenCode 可以從專案讀取 `AGENTS.md`。倉庫已經有這份指引，照自己的工作說明即可。 [專案指引載入方式](https://opencode.ai/docs/instructions/) · [Plan 和 Build 的用途](https://opencode.ai/docs/agents/)

## 5. 讓 Agent 實際改一個檔案

1. 先確認 GitHub Desktop 的 **Current Branch** 是你的工作分支。OpenCode 要開同一份本機資料夾。
2. 當你決定要實際改檔時，在 OpenCode 切到 **Build**，說清楚哪個檔案和要改什麼。例如：「請在 D 的手冊補一句，手機測試時要記下瀏覽器版本。直接改那份文件就好，改完告訴我放在哪一段。」
3. 如果跳出檔案權限詢問，確認是剛才指定的檔案再放行。改完後，可以接著說：「幫我看一下這次一共改了哪些檔案。」
4. 回 GitHub Desktop 看 **Changes**。點檔案對照新增與移除的內容。若只看到 Agent 在聊天裡列了一段文字，先確認是否還在 Plan，或請它確認實際存檔位置。
5. 看過差異後，依 [提交與上傳步驟](DEVELOPMENT_GUIDE.md#3-檢查修改再交給組員) 自己 Commit、Push，並提出合併申請。未送出的本機修改會先留在電腦上。

## 卡住時先看這裡

| 畫面或狀況 | 可以先做什麼 |
| --- | --- |
| GitHub 顯示找不到倉庫 | 用收到邀請的帳號登入，確認邀請已接受。GitHub 登入與 OpenCode 的模型供應商連線是兩件事。 |
| Agent 看不到組員手冊 | 確認 OpenCode 開的是 GitHub Desktop 裡同一個資料夾，再確認目前分支已有手冊。 |
| Agent 一直給建議，沒有改檔 | 確認正在使用 Build，請它直接改指定檔案，再去 GitHub Desktop 查看 Changes。 |
| Changes 多出其他檔案 | 先暫停提交，點開差異確認來源，請 Agent 只收回它此次多做的改動。 |
| Windows 裝完 Git 仍找不到 | 完全退出並重開 OpenCode，再請它查一次 Git 版本。 |
| 模型找不到或暫時無法使用 | 對照官方免費模型清單，截下錯誤訊息並請組員一起確認。 |
