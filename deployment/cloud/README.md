# Google Cloud 虛擬機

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
