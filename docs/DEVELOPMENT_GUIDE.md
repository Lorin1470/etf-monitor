# 第一次用 GitHub 提交作業

如果只是試用網站、測功能或截圖，開啟 [展示網站](https://0050.minerdog.qzz.io/) 就能開始。需要改倉庫檔案時，再走下面的流程。

```mermaid
flowchart LR
    A["下載專案到電腦"] --> B["更新 main"]
    B --> C["開自己的分支"]
    C --> D["改檔案並檢查"]
    D --> E["Commit<br/>存成一筆紀錄"]
    E --> F["Push<br/>把分支送上 GitHub"]
    F --> G["Pull Request<br/>請組員看修改"]
```

## 1. 把專案下載到電腦

1. 接受專案管理者發的邀請，用同一個 GitHub 帳號登入 [GitHub Desktop](https://desktop.github.com/)。
2. 選 **File → Clone Repository**。在 **GitHub** 分頁找 `etf-monitor`，也可以到 **URL** 分頁貼上管理者提供的倉庫網址。
3. **Local Path** 是電腦上的存放位置。選一個找得到的資料夾，再按 **Clone**。如果電腦已經有專案副本，用 **File → Add Local Repository** 加入即可。

畫面與按鈕位置見 [GitHub 官方下載截圖](https://docs.github.com/en/desktop/adding-and-cloning-repositories/cloning-and-forking-repositories-from-github-desktop)。

## 2. 更新共用版本，建立自己的分支

1. 左上 **Current Repository** 選到專案。接著在 **Current Branch** 選 `main`。
2. 點 **Fetch origin** 檢查更新。出現 **Pull origin** 就再點一下，把更新下載到電腦。
3. 點 **Current Branch → New Branch**，輸入例如 `docs/role-d-test-guide`，再點 **Create Branch**。看上方分支名稱，確認已切到自己剛建的分支。
4. 用 **Repository → Show in Finder**（Mac）或 **Show in Explorer**（Windows）找到專案資料夾。用平常的文字編輯器開啟指定檔案，修改後存檔。副檔名 `.md` 是 Markdown，`#` 可標題、`- ` 可列項目。

如果換分支時 GitHub Desktop 問你怎麼處理未存成提交的修改，先確認它屬於哪個任務，避免把上一份作業帶進新分支。 [GitHub 官方分支圖解](https://docs.github.com/en/desktop/making-changes-in-a-branch/managing-branches-in-github-desktop)

## 3. 檢查修改，再交給組員

1. 在左側 **Changes** 確認檔名，點每個檔案看右側內容。綠色是加入，紅色是移除。確認只勾選要交的檔案，並確認畫面沒有密碼、金鑰、LINE Token 或個人資料。
2. 在左下 **Summary** 寫一句修改內容，例如 `docs: 補上模擬行情測試步驟`。按 **Commit to …**，先把紀錄存到自己電腦。
3. 初次上傳點 **Publish branch**，後續點 **Push origin**。
4. 點 **Preview Pull Request → Create Pull Request**，進入 GitHub 網頁。確認 **base** 是 `main`，**compare** 是自己的分支。在說明寫上「改了什麼、怎麼檢查、還有什麼待確認」，再提出合併申請給組員審查。
5. 組員請你修正時，在原分支修改、再次 Commit、再 Push。原申請會更新。由團隊同意的人合併。

如果看不到倉庫或無法上傳，先確認登入的帳號與專案權限。遇到合併衝突，先和改到同一檔案的組員確認。 [GitHub 官方合併申請截圖](https://docs.github.com/en/desktop/working-with-your-remote-repository-on-github-or-github-enterprise/creating-an-issue-or-pull-request-from-github-desktop)

## 在自己電腦開網站

適合修改網頁或驗證程式時使用。先確認已安裝 Python 3，在終端機執行 `python3 --version`。Windows 可用 `py -3 --version`，下面的 `python3` 也一併換成 `py -3`。

1. 用編輯器開整個專案資料夾，從編輯器開啟終端機。執行 `ls` 或 Windows 的 `dir`，看到 `README.md`、`backend` 和 `frontend` 就在正確的位置。
2. 第一個終端機執行後端，保留視窗運作。

   ```sh
   python3 backend/server.py
   ```

3. 在同一資料夾開第二個終端機，執行網頁服務。

   ```sh
   python3 -m http.server 8080 --bind 127.0.0.1 --directory frontend
   ```

4. 在瀏覽器開 [http://localhost:8080](http://localhost:8080)。先用「開啟模擬行情」試滑桿。真實行情第一次載入需要時間，若仍無法顯示，保留錯誤文字給 A。
5. 用完可在兩個終端機各按一次 `Ctrl+C` 停止。若出現「連接埠已被使用」，先確認是否已有一份專案服務正在跑。模擬頁本機設定使用 8080 和 8000，遇到其他服務占用時請先問 A。

## 讓 AI 幫忙

1. 在 Agent 工具中開啟或選取這個專案資料夾。該工具若只能聊天，把本次需要的文件內容提供給它，並請它先給建議。
2. 複製自己手冊下方的範例，換成這次任務。寫清楚允許修改的檔案，以及期待它怎麼確認結果。
3. 照上面的 **Changes** 流程檢查。工作涉及實際部署、推播、帳號設定或未確認需求時，先和負責組員確認。憑證及私人資料留在團隊指定的安全位置。
