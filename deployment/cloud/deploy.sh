#!/bin/bash
# 由 main 部署工作以 root 執行；不啟動 LINE、不碰資料庫與憑證。
set -Eeuo pipefail
umask 022
archive=$(realpath "$1")
sha=$2
[[ "$sha" =~ ^[0-9a-f]{40}$ ]] || { echo '無效的 Git SHA' >&2; exit 2; }
state=${ETF_DEPLOY_STATE:-/opt/etf-monitor}
live=${ETF_DEPLOY_LIVE:-/opt/etf-monitor-demo}
lock=${ETF_DEPLOY_LOCK:-/run/lock/etf-monitor-deploy.lock}
mkdir -p "$state/releases"
exec 9>"$lock"
flock -n 9 || { echo '已有部署進行中' >&2; exit 1; }
release="$state/releases/$sha"
digest=$(python3 - "$archive" <<'PYHASH'
import hashlib, sys
with open(sys.argv[1], 'rb') as handle:
    print(hashlib.file_digest(handle, 'sha256').hexdigest())
PYHASH
)
if [ -d "$release" ]; then
  test "$(cat "$release/.archive-sha256")" = "$digest"
else
  staging=$(mktemp -d "$state/releases/.stage.XXXXXX")
  python3 - "$archive" "$staging" <<'PY'
import pathlib, sys, tarfile
with tarfile.open(sys.argv[1]) as archive:
    for member in archive.getmembers():
        path = pathlib.PurePosixPath(member.name)
        if path.is_absolute() or '..' in path.parts or not (member.isfile() or member.isdir()):
            raise ValueError('封裝含不安全路徑或連結')
    archive.extractall(sys.argv[2])
PY
  (cd "$staging" && python3 -m unittest discover -s tests -v)
  chmod 0755 "$staging"
  printf '%s\n' "$digest" > "$staging/.archive-sha256"
  mv "$staging" "$release"
fi

switch_to() {
  python3 - "$1" "$live" <<'PY'
import os, pathlib, sys, tempfile
live = pathlib.Path(sys.argv[2])
temporary = pathlib.Path(tempfile.mkdtemp(prefix='.etf-switch-', dir=live.parent))
os.symlink(sys.argv[1], temporary / 'link')
os.replace(temporary / 'link', live)
temporary.rmdir()
PY
}
if [ -L "$live" ]; then
  previous=$(realpath "$live")
elif [ -d "$live" ]; then
  previous=$(mktemp -d "$state/legacy.XXXXXX")
  rmdir "$previous"
  mv "$live" "$previous"
else
  echo '找不到目前版本；需先由管理者安裝既有服務' >&2
  exit 1
fi
rollback() {
  trap - ERR
  echo '部署失敗，回復上一版' >&2
  switch_to "$previous"
  systemctl restart etf-monitor-api etf-monitor-web
  exit 1
}
trap rollback ERR
switch_to "$release"
systemctl restart etf-monitor-api etf-monitor-web
healthy=0
for attempt in {1..15}; do
  printf '健康檢查 %s/15\n' "$attempt"
  if python3 "$release/deployment/cloud/healthcheck.py" "$release"; then
    healthy=1
    break
  fi
  sleep 1
done
test "$healthy" = 1
trap - ERR
printf 'VM_DEPLOY_OK %s\n' "$sha"
