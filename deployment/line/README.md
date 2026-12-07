# LINE 通知部署（給組員 A）

這份說明只涵蓋 LINE 發送元件。程式與網站本身的部署方式不變。

[notify.py](../../line/notify.py) 預設**不會自動執行**。套用這份步驟後，只有手動啟動服務或有人呼叫時才會發送；**不要 enable 排程**，除非全組決定要開始正式推播。

## 0. 先確認程式已在 VM 上

VM 上要有 `line/notify.py`（及 `tests/test_line_notify.py` 可選）。若開機指令碼是從 Git 安裝，確認分支已包含這個檔案。

找出專案目錄與服務使用者，下面的 `<PROJECT_DIR>` 與 `<SERVICE_USER>` 都用這裡查到的值替換：

```sh
systemctl show etf-monitor-api -p User -p Group -p ExecStart
```

## 1. 建立憑證檔

目前 VM 的專案目錄為 `/opt/etf-monitor-demo`，使用者為 `nobody`、主群組為 `nogroup`。範本不另設 Group，由 systemd 使用主群組；使用者與群組名稱不一定相同。

憑證只放在 VM 本機，不進 Git。用 root 建立，權限 `600`：

```sh
sudo install -d -m 750 /etc/etf-monitor
sudo install -m 600 -o root -g root /dev/null /etc/etf-monitor/line.env
sudo nano /etc/etf-monitor/line.env
```

內容（值由組員 C 在 LINE Developers Console 取得，格式見 [line.env.example](line.env.example)）：

```
LINE_CHANNEL_ACCESS_TOKEN=...
LINE_TO=U...
```

`LINE_TO` 是收件人 user ID。測試階段只填 C 自己；正式推播要換成實際收件人，並先確認去重與額度。

## 2. 確認資料庫可寫

去重紀錄寫在資料庫的 `line_deliveries` 表，服務使用者要能寫入行情資料庫：

```sh
sudo -u <SERVICE_USER> test -w /var/lib/etf-monitor/market.sqlite3 && echo writable
```

不可寫時先修正擁有者或權限，不要改成全域可寫。

## 3. 安裝 systemd unit

複製 [etf-monitor-line.service](etf-monitor-line.service) 到 `/etc/systemd/system/`，把 `<PROJECT_DIR>`、`<SERVICE_USER>` 換成實際值：

```sh
sudo cp etf-monitor-line.service /etc/systemd/system/
sudo sed -i 's#<PROJECT_DIR>#/opt/etf-monitor-demo#; s#<SERVICE_USER>#nobody#' /etc/systemd/system/etf-monitor-line.service
sudo systemctl daemon-reload
```

## 4. 先乾跑，再手動送一次

乾跑不會呼叫 LINE，只印出要送的內容。`systemctl start` 不能加參數，所以直接執行：

```sh
sudo -u <SERVICE_USER> env \
  ETF_MONITOR_DB=/var/lib/etf-monitor/market.sqlite3 \
  ETF_MONITOR_RULES=/etc/etf-monitor-rules.json \
  python3 <PROJECT_DIR>/line/notify.py --dry-run
```

乾跑不需要 Token 或收件 ID，勿用命令列展開憑證檔。

2026-12-07 在既有 VM 查核：資料庫可由服務使用者寫入，乾跑可讀取事件；憑證檔尚不存在，LINE unit 尚未安裝，`curl -6 https://api.line.me/v2/bot/info` 無法解析 IPv6 位址。因此目前不能宣稱手機實際收訊可用。需另行確認 LINE 的對外連線方案及收件人，再測試真實發送；不要只安裝 timer 就視為完成。

確認網路、憑證與測試收件人，並取得發送授權後，用服務送一次：

```sh
sudo systemctl start etf-monitor-line
sudo systemctl status etf-monitor-line
sudo journalctl -u etf-monitor-line -n 50 --no-pager
```

第二次啟動時，同日事件應顯示「先前已發送，略過」，代表去重生效。

## 5. 要停止或回滾

```sh
sudo systemctl stop etf-monitor-line
sudo systemctl disable etf-monitor-line   # 只有在有 enable 過時才需要
sudo rm /etc/etf-monitor/line.env
```

停止後到 LINE Developers Console 重新 Issue Channel access token，讓舊的失效。

## 6. 自動發送（尚未啟用）

[etf-monitor-line.timer](etf-monitor-line.timer) 是預留的排程範例，**預設不要安裝或 enable**。要開始正式推播前需先確認：

- 由誰負責呼叫（排程或後端檢查後觸發）
- 冷卻時間、每月額度與失敗重試
- 兩台 VM 不會重複發送
- `PREFIX` 是否要從「【測試】」改成正式文字

確認後再由 A 決定用 timer，或在後端檢查流程中呼叫。

## 檢查清單

- [ ] VM 上有 `line/notify.py`
- [ ] `/etc/etf-monitor/line.env` 存在，權限 600、root 擁有
- [ ] 服務使用者可寫入行情資料庫
- [ ] 乾跑文字正確
- [ ] 手動執行後手機收到，`line_deliveries` 有紀錄
- [ ] 第二次執行被去重擋下
- [ ] 沒有 enable timer
