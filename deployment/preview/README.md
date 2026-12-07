# B 分支的線上前端預覽

預覽網址為 https://0050test.minerdog.qzz.io/ ，模擬頁為 https://0050test.minerdog.qzz.io/demo.html 。Cloudflare Pages 專案使用 `etf-monitor-preview`。

## 分支與更新方式

- 部署設定提交到 `team/a-maintainer`，經確認後才合併 `main`。
- Pages 的 Production branch 設為 `team/b-frontend`。這只是 Pages 專案的名稱，對應的是預覽站，不是現有正式展示站。
- 隊友推送 B 分支後，Pages 自動部署。等部署成功後重新整理網址即可看到；僅在本機存檔不會更新線上版本。
- B 分支不需要合併 A 的設定；建置時讀取 A 分支的部署程式，再搭配這次 B 提交的 `frontend/`。A 的部署設定更新後，需在 Pages 對 B 的最新部署選擇「重試部署」，或等待 B 下一次推送。
- 不自動合併任何分支。正式站 https://0050.minerdog.qzz.io/ 仍由既有 VM 與 Tunnel 提供。

## Cloudflare Pages 設定

| 欄位 | 設定 |
| --- | --- |
| GitHub repository | `Lorin1470/etf-monitor` |
| Production branch | `team/b-frontend` |
| Framework preset | None |
| Root directory | 倉庫根目錄（留空） |
| Build output directory | `preview-dist` |
| Functions compatibility date | `2026-12-07` |
| Custom domain | `0050test.minerdog.qzz.io` |

Build command：

```sh
git fetch origin team/a-maintainer:refs/remotes/origin/team/a-maintainer && git show refs/remotes/origin/team/a-maintainer:deployment/preview/build.sh | sh
```

GitHub App 僅選取本倉庫。新增自訂網域時，由 Pages 建立對應的 DNS 記錄與 HTTPS。無需新增 VM 或將後端 Token 放進 GitHub。

## API 與驗證

Pages 的 `_worker.js` 僅轉接 `GET`／`HEAD` 的 `/api/market` 和 `/api/demo/quote` 至既有正式站的公開讀取介面，保留查詢參數；不轉送 Cookie、Authorization 或寫入請求。上游逾時或離線回傳 JSON 502。此站用來預覽 B 的前端，不會預覽尚未部署的後端修改，也不啟動背景監控或 LINE 發送。

靜態檔案要求瀏覽器重新驗證快取，API 不快取，並設定 `X-Robots-Tag: noindex`。此標頭不是存取限制，預覽網址仍公開。

```sh
node --test deployment/preview/worker.test.mjs
python3 -m unittest discover -s tests -v
git diff --check
```

上線後檢查首頁行情、條件試算、模擬頁 100 元顯示等待、98 元顯示到價預覽。Pages 部署記錄應顯示 B 分支提交，建置日誌另記錄 A 部署設定的提交。確認工作區的 `output/` 未納入提交。
