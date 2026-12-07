# Google Cloud 虛擬機

## main 更新後自動部署

由 A 檢查隊友的工作分支並透過 PR 合併 `main`。`.github/workflows/vm.yml` 對 PR 執行測試，只有 main 的 push 或 main 上的手動執行才會部署。B 的 Pages 預覽流程不變。

GitHub Actions 使用 Google Workload Identity Federation 的短期憑證，透過既有 IAP SSH 傳送 Git 封裝；不需要 Google 私鑰或新增公開 SSH 埠。Action 版本固定為提交 SHA。參考 [Google 驗證 Action](https://github.com/google-github-actions/auth) 與 [IAP TCP 轉送](https://docs.cloud.google.com/iap/docs/using-tcp-forwarding)。

### 一次性設定（管理者）

1. 審查並確認 `setup-wif.sh` 所列的雲端存取權後，在登入 Google Cloud 的 Cloud Shell 執行 `bash deployment/cloud/setup-wif.sh --apply`。
2. 僅信任倉庫 ID `1483211697`、`refs/heads/main`、本工作流程的 push／手動執行。專用帳號只可更新 ETF VM 的中繼資料；IAP 限定 `10.50.0.2:22`，另有部署需要的專案與操作狀態讀取權。
3. 將輸出的 `GCP_WIF_PROVIDER`、`GCP_DEPLOY_SERVICE_ACCOUNT` 存入 GitHub 倉庫的 Actions **Variables**。它們是資源名稱，並非私鑰。
4. 第一次切換前備份 VM 的 startup-script 中繼資料及目前版本。既有開機指令內嵌舊檔案，工作流程先換成只啟動現有版本的 `startup.sh`，成功後才切換版本，避免中繼資料更新失敗卻已上線新版。若版本安裝失敗，新的開機指令仍能啟動回復的舊版。保留既有 API、網頁與 Tunnel 的 systemd 設定。

### 部署與回復

版本位於 `/opt/etf-monitor/releases/<完整提交 SHA>`，`/opt/etf-monitor-demo` 是目前版本連結；第一次安裝會保留原目錄至 `/opt/etf-monitor/legacy.*`。部署鎖與 Actions concurrency 避免同時切換版本。

部署前執行 Python 測試；切換後重新啟動 API、網頁，再檢查行情、98.1／98／97.9／100 元的模擬判斷，以及提供的 app.js 是否為本次版本。失敗會切回前一版本並重啟服務，工作流程維持失敗狀態，供 A 查看日誌。

`/var/lib/etf-monitor/market.sqlite3`、`/etc/etf-monitor-rules.json`、Tunnel 設定及 `/etc/etf-monitor/line.env` 均在版本目錄之外，部署不覆寫。沒有自動資料庫遷移。舊版本保留，由管理者檢查後整理。

同一提交可在 Actions 選擇重新執行。若要回到更早版本，以 PR 撤回造成問題的修改，再讓 main 部署；不要強制推送。

### LINE 驗證界線

部署程式不啟動 LINE，也不安裝或啟用 LINE timer。程式的去重目前僅涵蓋成功後的循序執行，並行或送出成功但回應遺失仍有重複風險；預設會讀取歷史事件，正式啟用前須處理過期事件及確認收件人。詳見 [LINE 部署說明](../line/README.md)。

規劃使用 Google Cloud 的 Linux 虛擬機持續監控行情與發送正式 LINE 通知，並配置獨立網域。這裡預計記錄啟停方式、運作檢查、正式通知切換及成本管理。

老師是否接受雲端虛擬機、主機規格、預算與切換流程均待確認。正式部署需要事先取得許可。

## 啟動與維護

前端與後端為兩個獨立程序，可共用一台 VM。建議先選 us-west1 的一般 e2-micro、10 GB pd-standard 開機磁碟及 Debian，省略外部 IPv4。免費額度由帳單帳戶共用，建立前須確認既有使用量。[免費層說明](https://cloud.google.com/free/docs/free-cloud-features#compute)

在本機或 VM 的專案根目錄開啟兩個終端機，各執行一條指令。兩個服務都只監聽本機，使用 Python 3 標準函式庫。

```sh
python3 backend/server.py
```

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory frontend
```

本機可直接開啟 http://localhost:8080 。VM 展示需將兩個連接埠一起轉送。

在展示者電腦執行以下指令，將大寫欄位換成實際資源名稱，再開啟 http://localhost:8080 。

```sh
gcloud compute ssh VM_NAME --project=PROJECT_ID --zone=ZONE --tunnel-through-iap -- -N -L 8080:127.0.0.1:8080 -L 8000:127.0.0.1:8000
```


## 公開網站

[0050.minerdog.qzz.io](https://0050.minerdog.qzz.io/) 透過專用 Cloudflare Tunnel `etf-monitor-gce` 連至 Google Cloud 的 `etf-monitor-demo`。VM 在 `us-west1-b`，使用專用 VPC `etf-monitor-vpc`、外部 IPv6 及僅限 IAP 來源的 SSH 管理。前端與 API 各自監聽 VM 本機。

| Cloudflare 路徑 | VM 服務 |
| --- | --- |
| `^/api/(market\|demo/quote)$` | `http://127.0.0.1:8000` |
| 其餘路徑 | `http://127.0.0.1:8080` |

開機指令碼負責安裝專案版本。用 `systemctl status etf-monitor-api etf-monitor-web etf-monitor-tunnel` 查看服務，行情快取位於 `/var/lib/etf-monitor/market.sqlite3`。從 VM 執行 `curl http://127.0.0.1:8000/api/market` 可查核行情。Tunnel Token 存在 VM 的受限檔案，由 systemd 提供給服務。

證交所行情主機目前僅能走 IPv4。VM 透過既有 Workers 免費方案上的 `etf-monitor-twse` 轉接，每次只讀取 0050 固定資料。VM 以 `ETF_MONITOR_TWSE_URL` 設定轉接網址。Workers 或來源暫時失敗時保留先前行情。Google Cloud 磁碟及傳輸仍適用帳單帳戶共用額度。[Google Cloud 免費層](https://cloud.google.com/free/docs/free-cloud-features#compute) · [Workers 免費層上限](https://developers.cloudflare.com/workers/platform/limits/)
