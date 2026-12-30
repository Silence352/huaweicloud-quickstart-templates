#!/usr/bin/env bash
set -Eeuo pipefail
LOG_FILE=/var/log/quickstart-bootstrap.log
exec > >(tee -a "$LOG_FILE") 2>&1
echo "[quickstart] bootstrap started at $(date -Is)"
if command -v dnf >/dev/null 2>&1; then dnf install -y python3
elif command -v yum >/dev/null 2>&1; then yum install -y python3
elif command -v apt-get >/dev/null 2>&1; then apt-get update -y; DEBIAN_FRONTEND=noninteractive apt-get install -y python3
else echo 'No supported package manager found'; exit 1; fi
mkdir -p /opt/quickstart-demo
cat >/opt/quickstart-demo/index.html <<'HTML'
<!doctype html><html><body><h1>Huawei Cloud Quickstart Demo</h1><p>Provisioned by UserData.</p></body></html>
HTML
nohup python3 -m http.server 80 --directory /opt/quickstart-demo >/var/log/quickstart-http.log 2>&1 &
echo "[quickstart] bootstrap completed at $(date -Is)"
