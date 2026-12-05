# 開發與本機操作

第一次接手專案，請從 [OpenCode Desktop 新手教學](OPENCODE_GUIDE.md) 開始。安裝 Git、下載倉庫、開分支和上傳都可以請 Agent 協助。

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
