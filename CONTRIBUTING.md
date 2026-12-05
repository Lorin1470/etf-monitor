# 組員協作規範

預設可協作的內容是專案規劃與文件。功能任務須有明確指示。開始前，先閱讀 [Coding Agent 規範](AGENTS.md)、[暫定分工](docs/TEAM_ROLES.md)及[決策紀錄](docs/DECISIONS.md)，並和組員確認本次工作的範圍。

## 從修改到合併

1. 在 GitHub Desktop 更新本機的 `main`，再從它建立工作分支，例如 `docs/update-requirements`。
2. 只修改本次任務相關的檔案。需要改到別人負責的部分時，先和對方討論。
3. 提交前查看每個檔案的變更，確認沒有多餘修改、密碼、API 金鑰、LINE Token 或個人資料。用簡短的提交訊息，例如 `docs: 補充課程驗收問題`。
4. 推送自己的工作分支，再開啟 Pull Request（合併申請）。說明修改內容、驗證方式與結果、尚待確認的事項。文件修改可記錄連結、內容或排版檢查。
5. 請相關組員審查，依回饋修正，並由團隊同意的成員執行合併。日常協作不直接推送至 `main`，也不擅自合併其他組員的修改。

[GitHub Desktop 圖解教學](docs/DEVELOPMENT_GUIDE.md)有 GitHub Desktop 操作步驟與 Coding Agent 指令範例。
