#!/usr/bin/env bash
set -Eeuo pipefail
LOG_FILE=/var/log/quickstart-bootstrap.log
exec > >(tee -a "$LOG_FILE") 2>&1
echo "[quickstart] bootstrap started at $(date -Is)"
exec 9>/run/quickstart-demo.lock
flock -x 9
if command -v dnf >/dev/null 2>&1; then dnf install -y python3
elif command -v yum >/dev/null 2>&1; then yum install -y python3
elif command -v apt-get >/dev/null 2>&1; then apt-get update -y; DEBIAN_FRONTEND=noninteractive apt-get install -y python3
else echo 'No supported package manager found'; exit 1; fi
mkdir -p /opt/quickstart-demo
cat >/opt/quickstart-demo/index.html <<'HTML'
<!doctype html><html><body><h1>Huawei Cloud Quickstart Demo</h1><p>Welcome! Provisioned by UserData.</p>
<p>Quickstart-L3-Ready</p></body></html>
HTML
pid_file=/run/quickstart-demo.pid
server=(python3 -m http.server 80 --directory /opt/quickstart-demo)
running() {
  [[ $pid =~ ^[1-9][0-9]*$ && -r /proc/$pid/cmdline ]] &&
    cmp -s <(printf '%s\0' "${server[@]}") "/proc/$pid/cmdline"
}

pid=
if [[ -f $pid_file ]]; then read -r pid <"$pid_file" || pid=; fi
if ! running; then
  nohup "${server[@]}" 9>&- </dev/null >>/var/log/quickstart-http.log 2>&1 &
  pid=$!
  echo "$pid" >"$pid_file"
fi

for attempt in {1..10}; do
  sleep 0.5
  running || break
  if curl -q --noproxy '*' -fsS --max-time 2 http://127.0.0.1:80/ |
    cmp -s - /opt/quickstart-demo/index.html && running; then
    echo "[quickstart] bootstrap completed at $(date -Is)"
    exit 0
  fi
done
echo "[quickstart] HTTP startup failed on port 80. Check /var/log/quickstart-http.log" >&2
exit 1
