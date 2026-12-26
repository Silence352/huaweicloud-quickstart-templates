#!/usr/bin/env bash
set -Eeuo pipefail
exec > >(tee -a /var/log/hot-topics-bootstrap.log) 2>&1

if command -v dnf >/dev/null 2>&1; then
  dnf install -y python3
elif command -v yum >/dev/null 2>&1; then
  yum install -y python3
elif command -v apt-get >/dev/null 2>&1; then
  apt-get update -y
  DEBIAN_FRONTEND=noninteractive apt-get install -y python3
else
  echo 'No supported package manager found' >&2
  exit 1
fi

install -d -m 0755 /opt/hot-topics
printf '%s' '${app_base64}' | base64 -d > /opt/hot-topics/app.py
cat >/etc/systemd/system/hot-topics.service <<'UNIT'
[Unit]
Description=Hot topics dashboard
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=nobody
WorkingDirectory=/opt/hot-topics
ExecStart=/usr/bin/python3 /opt/hot-topics/app.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now hot-topics.service
