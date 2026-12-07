#!/bin/sh
# 從 B 的檢出版本複製前端，部署設定則固定讀取 A 分支。
set -eu

preview_config_ref=${PREVIEW_CONFIG_REF:-refs/remotes/origin/team/a-maintainer}
mkdir preview-dist
cp -R frontend/. preview-dist/
git show "${preview_config_ref}:deployment/preview/worker.mjs" > preview-dist/_worker.js

cat > preview-dist/_routes.json <<'JSON'
{"version":1,"include":["/api/*"],"exclude":[]}
JSON
cat > preview-dist/_headers <<'HEADERS'
/*
  Cache-Control: no-cache
  X-Robots-Tag: noindex
HEADERS
printf '預覽前端版本：%s\n' "$(git rev-parse HEAD)"
printf 'A 部署設定版本：%s\n' "$(git rev-parse "$preview_config_ref")"
