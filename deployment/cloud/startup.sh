#!/bin/bash
# 版本已保存在磁碟；不再解壓舊版封裝。
set -euo pipefail
test -d /opt/etf-monitor-demo
systemctl start etf-monitor-api etf-monitor-web etf-monitor-tunnel
