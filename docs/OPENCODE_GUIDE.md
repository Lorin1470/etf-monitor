# OpenCode Desktop 新手操作教學

第一次只要做到第 3 步，找到自己的手冊就可以先停。想對照畫面時，[點這裡到圖解 PDF](OPENCODE_GUIDE.pdf)，再按 GitHub 預覽頁右上角的下載圖示（Download raw file）。建議下載到電腦後再開啟。

看到「貼到 OpenCode」時，按文字框右上角的複製按鈕，貼到 **OpenCode 的聊天框**並送出。一次貼一段，等它回覆再往下。

## 第一次設定

### 1. 先看網站現在的樣子

[開啟展示網站](https://0050.minerdog.qzz.io/)，看看首頁或點「開啟模擬行情」。

### 2. 想動手時，再開 OpenCode

1. 從 [OpenCode Desktop 官網](https://opencode.ai/desktop) 下載你電腦適用的桌面版。
2. 在 Windows 的檔案總管打開「本機」，到 D 槽按右鍵選「新增 → 資料夾」，命名為 `code`。有 D 槽可用 `D:\code`，只有 C 槽可用 `C:\code`。如果 C 槽不讓你建立，就在自己的「文件」裡建 `code`。Mac 也可以在 Finder 的「文件」裡建 `code`。打開 OpenCode，先選這個 `code` 資料夾開新對話。
3. 點聊天框下方的模型選擇器，選 **DeepSeek V4.1 Flash Free**。如果有 **Plan／Build** 選項，使用 **Build** 讓 Agent 能安裝工具和下載專案。

**貼到 OpenCode**

```text
請用 Git 下載 https://github.com/Lorin1470/etf-monitor 到目前的資料夾。沒有 Git 的話，先告訴我怎麼安裝，再帶我做。完成後告訴我 etf-monitor 資料夾在哪裡。
```

倉庫是公開的，下載時可以先跳過 GitHub 登入。等 Agent 回覆資料夾位置，再往下。

### 3. 找到自己的手冊

回到 OpenCode 首頁，開啟 Agent 回報的 `etf-monitor` 資料夾，例如 `D:\code\etf-monitor` 或 `C:\code\etf-monitor`。它的最外層會有 `README.md` 和 `AGENTS.md`。開一個新對話，把下面的 B 換成自己的組員代號。

**貼到 OpenCode**

```text
我是組員 B，請幫我找到我的手冊，先別改檔。
```

**完成了**：Agent 能找到自己的手冊，例如 `docs/team/B.md`，就代表專案開對了。可以先看看手冊，等要改檔時再往下。

## 真的要改檔時

### 4. 改一小段，馬上看結果

在專案對話用 **Build**。這句以 B 為例，換成自己的代號和想改的位置。

**貼到 OpenCode**

```text
我是組員 B。請確認並切到我的工作分支。把首頁收盤價的字放大一點，只改這塊樣式。改完幫我開本機預覽，給我網址。這次先留本機。
```

打開 Agent 給的本機網址，重新整理就能看改動。可以先試一小塊，再決定要保留或撤回。 [本機預覽與復原方式](DEVELOPMENT_GUIDE.md)

### 5. 完成一小段，就讓 Agent 上傳

第一次上傳前，先用瀏覽器接受小組的 GitHub 協作者邀請，再請 Agent 帶你登入。若已經登入且能推送，可以跳過這段。

**貼到 OpenCode**

```text
我已接受小組邀請。請帶我用瀏覽器登入 GitHub。若缺少 GitHub CLI，請先協助安裝。登入後確認 Git 可以推送到我的工作分支。
```

完成一小段並驗證後，Agent 會把這段改動存成一筆提交，再推送到自己的工作分支。若前一步說了「先留本機」，看完結果後可以接著說：

**貼到 OpenCode**

```text
這一小段我看過了。請提交並推到我的工作分支，完成後給我 GitHub 連結。
```

如果你是 B，推送到 `team/b-frontend` 後，等自動部署完成，再重新整理 [0050test 線上預覽](https://0050test.minerdog.qzz.io/)。只在本機存檔時，繼續從本機網址看結果。線上版本沒更新時，可依 [B 分支預覽排錯](DEVELOPMENT_GUIDE.md#查看-b-分支的線上預覽) 檢查。

想請隊友審查時，可以再請 Agent 用這個分支開草稿合併申請。平常改檔、驗證和推送都在自己的工作分支。 [小組分支對照](../AGENTS.md#組員工作分支)

## 卡住再查

<details>
<summary>不知道要下載哪一個版本，或找不到免費模型</summary>

- Windows 到「設定 → 系統 → 關於」查 x64 或 ARM64。Mac 從「關於這台 Mac」看是 Apple 晶片或 Intel。可對照 [PDF 的下載畫面](OPENCODE_GUIDE.pdf)。
- 確認模型全名有 **Free**。找不到時先更新 OpenCode 再重開。這款模型是限時免費，仍找不到時請小組一起確認。 [官方免費模型清單](https://opencode.ai/zht/docs/console/models/)

</details>

<details>
<summary>Git 裝不起來，或裝完還是找不到</summary>

- 安裝時如果出現系統權限視窗，先看清楚正在安裝的工具。需要確認時，由本人在系統視窗操作。
- Windows 可以使用 [Git for Windows 安裝程式](https://git-scm.com/install/windows)。Mac 的 Git 可隨 [Apple 命令列工具](https://git-scm.com/install/mac) 安裝。
- 裝完仍找不到 Git，就完全退出 OpenCode 並重開，再請 Agent 查版本。

</details>

<details>
<summary>Agent 找不到手冊，或改完看不到結果</summary>

- 找不到手冊時，請它說出目前開啟的資料夾與分支。確認開的是 `etf-monitor`，可以看到 `README.md` 和 `AGENTS.md`。
- Agent 只有給建議時，若有 **Plan／Build** 選項就切到 **Build**，再說清楚要實際修改哪裡。
- 本機網頁打不開時，請 Agent 核對前端 8080 和後端 8000 是否在運作。 [本機預覽與排錯](DEVELOPMENT_GUIDE.md)

</details>

<details>
<summary>GitHub 沒跳出登入頁，或已登入但推送失敗</summary>

- 請 Agent 提供瀏覽器登入指令。Windows 可開 PowerShell，Mac 可開「終端機」，在那裡執行 `gh auth login --hostname github.com --git-protocol https --web`。只在 GitHub 官方授權頁輸入一次性代碼。
- 登入後請 Agent 核對目前 GitHub 帳號，並設定 Git 沿用這個登入。仍無法推送，確認帳號已接受協作者邀請。 [GitHub CLI 登入說明](https://docs.github.com/en/github-cli/github-cli/authenticating-with-github-cli)

</details>
