# 第一次用 OpenCode Desktop 做小組作業

你只需要打開 **OpenCode Desktop** 和瀏覽器。請 Agent 代辦安裝工具、下載專案、開分支和交作業。你在瀏覽器完成 GitHub 登入。每完成一小段，Agent 檢查後會先提交並推送到你的工作分支。

看到「貼到 OpenCode」時，用文字框右上角的複製按鈕，把整段貼進 **OpenCode 的聊天輸入框**。先做眼前這一步，等 Agent 回覆再往下。

```mermaid
flowchart LR
    A["安裝 OpenCode Desktop"] --> B["請 Agent 安裝工具，完成瀏覽器登入"]
    B --> C["下載專案並切到自己的分支"]
    C --> D["在 OpenCode 開啟該資料夾"]
    D --> E["請 Agent 先讀，再做一項小修改"]
    E --> F["請 Agent 顯示差異，自己確認"]
    F --> G["首次上傳完成 GitHub 登入，再推送工作分支"]
```

## 1. 先看網站現在的樣子

[開啟展示網站](https://0050.minerdog.qzz.io/)，看看首頁或點「開啟模擬行情」。

## 2. 想動手時，再開 OpenCode

### 安裝 OpenCode，選免費模型

1. 到 [OpenCode Desktop 官網](https://opencode.ai/desktop)，依自己的作業系統下載並安裝。Windows 如果不確定要選 x64 還是 ARM64，可以在「設定 → 系統 → 關於」查看系統類型。macOS 可以從「關於這台 Mac」查看晶片。
2. 打開 OpenCode Desktop，從首頁的專案開啟入口選一個自己可讀寫的資料夾。專案還沒下載時，可先用一個空的練習資料夾。選本機專案，讓 Agent 在你這台電腦上操作。
3. 開一個對話，點輸入框附近顯示的模型名稱或模型選擇器，搜尋 **DeepSeek V4.1 Flash Free**。確認完整名稱有 **Free**，再選取。每次開新對話可以看一下目前選的是哪個模型。
4. 如果找不到，先更新 OpenCode、重新開啟並查看模型清單。如果應用程式要求連接 OpenCode 帳號，從模型或供應商介面依指示辦理，完成後再回來找。免費供應可能調整。如果仍沒有這一款，先問小組要用哪個仍標示 **Free** 的模型。

官方將這款模型列為限時免費，模型 ID 是 `deepseek-v4.1-flash-free`。若畫面要求加值或訂閱，先確認選到的供應商與模型。 [OpenCode 繁中模型清單](https://opencode.ai/zht/docs/console/models/) · [模型選擇說明](https://opencode.ai/docs/models/)

### 請 Agent 檢查並協助安裝 Git

#### 檢查 Git

在 OpenCode 對話切到 **Build**，讓 Agent 可以執行安裝所需的系統工具。

**貼到 OpenCode**

```text
幫我看看這台電腦有沒有 Git，有的話告訴我版本。沒有的話，先告訴我你打算怎麼裝。
```

#### Git 還沒安裝時

Agent 通常會跑 `git --version`。看到 `git version …` 就可進下一步。如果找不到 Git，請複製下面的安裝訊息。

**貼到 OpenCode**

```text
可以，請用你剛說的官方方式幫我安裝，安裝後再檢查版本。
```

在 **Windows**，可以請 Agent 用 Windows 套件工具安裝 Git for Windows。若電腦沒有該工具或無法由 Agent 安裝，自己從 [Git for Windows 官方下載頁](https://git-scm.com/install/windows) 下載與電腦相符的安裝程式，按安裝畫面的指示完成。

在 **macOS**，可以請 Agent 啟動 Apple 的命令列工具安裝，裡面含 Git。出現 Apple 安裝視窗時，由你本人點選安裝。 [macOS 安裝說明](https://git-scm.com/install/mac)

若跳出權限詢問，先看它準備執行的操作是否與安裝 Git 有關，再允許該次操作。系統要求管理員確認時，你可以自己在系統視窗處理。密碼留在系統視窗。

完成後如果 Agent 還是找不到 Git，先完全退出並重開 OpenCode Desktop，再請它重新查版本。

### 下載公開倉庫

公開倉庫可直接下載。要上傳自己的工作分支時，再依第 5 步完成 GitHub 登入。

#### 下載專案

**貼到 OpenCode**

```text
請把 https://github.com/Lorin1470/etf-monitor 下載到我剛選的資料夾，完成後告訴我專案放在哪。已經有一份就先幫我確認位置。
```

如果 Agent 說找不到倉庫，先核對網址是 `https://github.com/Lorin1470/etf-monitor`，並確認瀏覽器能開啟同一個網址。

## 3. 找到自己的手冊

1. 在 OpenCode 回到首頁，從開啟專案或新增專案的位置，選 Agent 回報的專案資料夾。挑最外層那個，裡面可以直接看到 `README.md`、`AGENTS.md`、`frontend` 和 `docs`。
2. 在該專案開一個新對話，確認模型是 **DeepSeek V4.1 Flash Free**。想先了解文件，可以切到 **Plan**。

### 找自己的手冊

下面以 B 為例。請把組員字母換成自己的。第一次找到手冊就可以先停在這裡。

**貼到 OpenCode**

```text
我是組員 B，請幫我找到我的手冊，先別改檔。
```

確認回覆能指出 `docs/team/B.md` 或你的對應手冊。若它說找不到，先檢查專案是不是選成下載資料夾、空白練習資料夾或專案的子資料夾，再確認目前分支是否包含這些文件。

OpenCode 可以從專案讀取 `AGENTS.md`。倉庫已經有這份指引，照自己的工作說明即可。 [專案指引載入方式](https://opencode.ai/docs/instructions/) · [Plan 和 Build 的用途](https://opencode.ai/docs/agents/)

### Agent 問你要改哪裡時

你可以補一句你要的結果。它可能先幫你找檔案，再問要看哪一頁、要不要實際改檔，或要上傳到哪個分支。下面這句適合還沒決定要怎麼改時使用。

**貼到 OpenCode**

```text
先幫我看看和這件事有關的是哪些檔案。告訴我你建議改哪裡，等我看過再決定要不要改。
```

## 4. 改一小段，馬上看結果

### 切到自己的工作分支

在專案對話切到 **Build**。

**貼到 OpenCode**

```text
我是組員 D。請先確認有沒有未交的修改，再切到 AGENTS.md 指定給我的工作分支。請回報目前分支，先別改檔。
```

把 D 換成自己的組員代號。B～E 已有各自的工作分支，可以直接請 Agent 切換。先確認它回報的名稱與 [分支對照](../AGENTS.md#組員工作分支) 一致，再開始改檔。

### 試著改一處

下面以 D 的手冊為例。請換成你這次要修改的檔案和內容。

**貼到 OpenCode**

```text
請在 D 的手冊補一句，手機測試時要記下瀏覽器版本。直接改那份文件就好，改完告訴我放在哪一段。
```

### 先看修改內容

**貼到 OpenCode**

```text
把這次改動的檔名和修改前後給我看，也請檢查文件連結。先留在我電腦上。
```

對照自己交代的工作，確認每個檔案都是這次要交的，內容沒有憑證或私人資料。發現多改的地方可以請 Agent 修完再看一次。

## 5. 完成一小段，就讓 Agent 上傳

用瀏覽器登入收到小組邀請的 GitHub 帳號，接受邀請。確認能開啟 [ETF Monitor 倉庫](https://github.com/Lorin1470/etf-monitor)。

### 安裝 GitHub CLI 並登入

在 OpenCode 的專案對話切到 **Build**。

**貼到 OpenCode**

```text
請幫我檢查有沒有 GitHub CLI。沒有的話，用官方方式裝好，再帶我用瀏覽器登入 GitHub。
```

GitHub CLI 是 Agent 用來和 GitHub 溝通的小工具。若要手動安裝，可從 [GitHub CLI 官網](https://cli.github.com/) 下載。

請 Agent 啟動 GitHub.com 的 HTTPS 瀏覽器登入。它通常會執行 `gh auth login --hostname github.com --git-protocol https --web`。有一次性代碼時，把代碼輸入 GitHub 的授權頁。若 OpenCode 沒能開啟互動式登入，請它把登入指令告訴你，在 OpenCode 內建終端機貼上執行，依畫面完成。密碼、驗證碼和 Token 由你在官方頁面處理。

### 登入成功後

在瀏覽器完成授權後，回到同一個對話。

**貼到 OpenCode**

```text
我登入好了，請確認是我的 GitHub 帳號，並讓 Git 可以用這個登入下載或上傳專案。
```

Agent 可用 `gh auth status`、`gh auth setup-git`。若已成功登入，之後通常可直接沿用。 [GitHub 官方登入與憑證說明](https://docs.github.com/en/github-cli/github-cli/authenticating-with-github-cli)

### 做完一小段就上傳

**貼到 OpenCode**

```text
接下來每完成一小段、驗證通過後，請把這段改動存成一筆 Git 提交，推到我的工作分支。告訴我怎麼看到結果。
```

像是改好首頁的一個區塊，或確認一則通知預覽可用，就可以先上傳這一段。需要自己先看時，可以說「這次先留本機」。第一次存提交時，如 Git 詢問作者資料，提供顯示名稱及 GitHub 可用的提交信箱，可選 GitHub 提供的 `noreply` 信箱。

### 需要隊友審查時

**貼到 OpenCode**

```text
請用這個分支開一份草稿合併申請，寫上改了什麼、驗證結果和待確認事項，然後把連結給我。
```

有 GitHub CLI 時 Agent 可以代開。團隊指定的人確認後再合併。 [GitHub CLI 合併申請說明](https://docs.github.com/en/github-cli/github-cli/quickstart)

## 卡住時先看這裡

| 畫面或狀況 | 可以先做什麼 |
| --- | --- |
| GitHub 顯示找不到倉庫 | 先確認網址及網路。要推送時才使用收到邀請的帳號登入。GitHub 登入與 OpenCode 的模型供應商連線是兩件事。 |
| Agent 看不到組員手冊 | 確認 OpenCode 開的是 Agent 下載的專案資料夾，再確認目前分支已有手冊。 |
| Agent 一直給建議，沒有改檔 | 確認正在使用 Build，請它直接改指定檔案，再請 Agent 顯示實際檔案差異。 |
| 差異多出其他檔案 | 先暫停提交，點開差異確認來源，請 Agent 只收回它此次多做的改動。 |
| Windows 裝完 Git 仍找不到 | 完全退出並重開 OpenCode，再請它查一次 Git 版本。 |
| 模型找不到或暫時無法使用 | 對照官方免費模型清單，截下錯誤訊息並請組員一起確認。 |
