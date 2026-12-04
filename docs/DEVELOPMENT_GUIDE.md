# 開發入門

目前只進行規劃文件協作。開始前閱讀 [README](../README.md)、[協作規範](../CONTRIBUTING.md)、[Coding Agent 規範](../AGENTS.md)及本次任務對應的文件。

## 用 GitHub Desktop 修改文件

1. 啟動 GitHub Desktop 並登入 GitHub。取得私人倉庫存取權後，從 GitHub Desktop 使用 Clone repository，把倉庫複製到自己的電腦。若已經有一份本機倉庫，可用 Add local repository 加入。
2. 選擇 `main`，先用 Fetch origin 檢查遠端更新，再依提示使用 Pull origin 下載更新。
3. 在 Current branch 建立自己的分支，例如 `docs/update-team-roles`。開啟本機專案資料夾，用文字編輯器修改指定的 Markdown 文件。
4. 回到 GitHub Desktop 的 Changes 檢查修改。確認檔案與內容正確後，填寫簡短訊息並提交到目前分支。Commit 是在本機保存一份修改紀錄。
5. 使用 Publish branch 或 Push origin 將工作分支送到 GitHub，再從 GitHub Desktop 或 GitHub 網頁建立 Pull Request。確認目標分支是 `main`、來源是自己的分支，描述修改與驗證結果，再請相關組員審查。

遇到合併衝突時，先查看受影響的檔案並和相關組員確認保留的內容。提交之後也可在同一工作分支修正，並再次推送更新合併申請。

## 用 Coding Agent 協助工作

團隊允許以 Vibe Coding 協助開發。可依需要使用 OpenCode Desktop、Google Antigravity、ChatGPT 或 Codex，也可用 GitHub Desktop 管理分支與提交。團隊不強制採用特定工具或付費模型。

把範圍、檔案及驗證方式說清楚，再請工具操作。規劃階段可用以下範例。

> 請使用繁體中文，先閱讀 AGENTS.md、README.md、docs/TEAM_ROLES.md 及 docs/DECISIONS.md。依我提供的內容，只修改 docs/TEAM_ROLES.md 的分工草案。請保留仍待確認的狀態，檢查文件連結及變更後，回報修改內容、驗證結果與待確認事項。此任務限 Markdown 文件。

提交前由組員逐項檢查工具產生的差異與敘述。私人倉庫中的資料也應依組員授權處理，密碼、API 金鑰、LINE Token 及收件人資料不得貼給工具或提交到 GitHub。
