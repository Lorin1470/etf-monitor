# VM 備份（2026-12-14，關機前）

備份來源：GCP VM `etf-monitor-demo`（us-west1-b），2026-12-14 15:41 用戶指示關閉 VM 前盤點。
程式本身不在此備份：main 合併後由 GitHub Actions 自動部署，VM 當時跑的版本即 main 的 `06fe4a4`（PR #20 合併）。

## 內容

| 檔案 | 原位置 | 說明 |
| --- | --- | --- |
| `market-dump.sql` | `/var/lib/etf-monitor/market.sqlite3` | SQLite 全表 SQL dump（25,780 bytes，sha256 `ce9233bbc7c67c937324087aaf253c2497e298ac27bbaef690f2149fdc5452d9`）。bars 291 筆（2025-10-01～2026-12-14）、bar_ohlc 70、signals 6、line_deliveries 6、shared_rules 1、refresh 15 |
| `etf-monitor-rules.json` | `/etc/etf-monitor-rules.json` | 後端規則檔：`{"target":98,"days":20,"below":0,"drop":2}`。注意網站共用規則存在 DB 的 shared_rules（target 82.97、sell 110），與此檔不同，兩者都已備份 |
| `systemd/etf-monitor-api.service` | `/etc/systemd/system/` | API（127.0.0.1:8091，DynamicUser，StateDirectory=etf-monitor） |
| `systemd/etf-monitor-web.service` | `/etc/systemd/system/` | 前端靜態站（127.0.0.1:8080） |
| `systemd/etf-monitor-tunnel.service` | `/etc/systemd/system/` | Cloudflare Tunnel（token 經 LoadCredential 讀 `/etc/etf-monitor/tunnel-token`，unit 本身無密鑰） |
| `systemd/etf-monitor-line.service` / `.timer` | `/etc/systemd/system/` | LINE 通知排程（週一至週五 14:00–23:00 每 15 分鐘，關機前 enabled 且實際有在發送，line_deliveries 最新一筆 2026-12-14） |
| `line-send.py` | `/usr/local/lib/etf-monitor/line-send.py` | LINE service 的包裝 script（設定 User-Agent、以台北日期呼叫 repo 的 `line/notify.py`） |

另外 VM 上曾有 transient unit `etf-monitor-refresh.timer`／`.service`（每小時 :40 UTC 更新行情），沒有 unit 檔案，2026-12-14 15:57 盤點時還在、16:03 已消失（transient unit，來源未確認，可能由開機指令建立），定義未能擷取；行情更新另有 API 即時抓取與 LINE 排程觸發，影響有限。`line-send.py` 是 `/usr/local/lib/etf-monitor/` 下 VM 獨有的 12 行包裝 script，一併備份於此目錄。

## 未備份（密鑰，不可進公開 repo）

- `/etc/etf-monitor/line.env`（LINE Channel Access Token 與收件人）
- `/etc/etf-monitor/tunnel-token`（Cloudflare Tunnel token）

VM 只是停止、未刪除，磁碟保留，兩者都還在磁碟上。日後若刪除 VM，須先到 LINE Developers 與 Cloudflare Zero Trust 重新發行 token 再填回。

## 還原方式（新 VM）

1. 依 `deployment/cloud/README.md` 建 VM、設定 WIF 自動部署，先讓 main 部署出 `/opt/etf-monitor/releases/<SHA>` 與 `/opt/etf-monitor-demo` 連結。
2. 放回規則檔：`sudo install -m 644 etf-monitor-rules.json /etc/etf-monitor-rules.json`
3. 放回 unit：`sudo install -m 644 systemd/*.service systemd/*.timer /etc/systemd/system/ && sudo systemctl daemon-reload`
4. 重建密鑰檔（權限 600、root 擁有）：`/etc/etf-monitor/line.env`、`/etc/etf-monitor/tunnel-token`，內容向 LINE Developers／Cloudflare 重新取得。
5. 還原資料庫：先啟動一次 api 讓 StateDirectory 建立，再停服務，把 dump 灌回：
   `sudo systemctl stop etf-monitor-api` 後以服務使用者身分執行
   `sqlite3 /var/lib/etf-monitor/market.sqlite3 < market-dump.sql`（檔案屬主須與 DynamicUser 的 StateDirectory 一致，必要時 chown 回 nobody:nogroup 或刪除後讓服務重建再匯入）。
6. 啟用服務：`sudo systemctl enable --now etf-monitor-api etf-monitor-web etf-monitor-tunnel`，LINE timer 是否啟用依當時決定（`etf-monitor-line.timer`）。
7. 放回 LINE 包裝 script：`sudo install -D -m 644 line-send.py /usr/local/lib/etf-monitor/line-send.py`
8. refresh 排程：原為 transient timer（每小時 :40 UTC），定義未擷取到；需要時以正式 unit 重建（每小時呼叫 API 更新或直接跑行情抓取），或確認開機指令是否會自動建立。
