#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

solution=$(cd -- "$(dirname -- "$0")/.." && pwd)
# shellcheck source=/dev/null
source "$solution/userdata/bootstrap.sh"
if [[ -n $(ss -H -ltn 'sport = :8090') ]]; then
  printf '%s\n' '请释放本机 8090 端口后再运行 Halo 冒烟测试。' >&2
  exit 1
fi

workspace=$(mktemp -d "${TMPDIR:-/tmp}/halo-smoke.XXXXXXXX")
project="halo-smoke-${workspace##*.}"
project=${project,,}
compose=(docker compose --env-file /dev/null --file "$workspace/compose.yaml" --project-name "$project")
cleanup() {
  local status=$?
  if (( status != 0 )); then "${compose[@]}" ps --all || true; fi
  if "${compose[@]}" down --timeout 15 >/dev/null; then
    rm -rf -- "$workspace"
  else
    printf '本地容器清理失败，测试目录为 %s\n' "$workspace" >&2
    exit 1
  fi
}
trap cleanup EXIT

mkdir -m 0700 "$workspace/secrets" "$workspace/data"
write_compose > "$workspace/compose.yaml"
cd -- "$workspace"
prepare_secrets
write_postgres_init postgres-init.sql
"${compose[@]}" config --quiet

start_compose() {
  timeout --kill-after=10s 210s "${compose[@]}" up --pull never -d --wait --wait-timeout 200
  curl --noproxy '*' --fail --silent --show-error --max-time 10 http://localhost:8090/actuator/health/readiness |
    jq -e '.status == "UP"' >/dev/null
}

sql() {
  "${compose[@]}" exec -T postgres psql -v ON_ERROR_STOP=1 -At -U halo -d halo -c "$1"
}

start_compose
if [[ ${HALO_BROWSER_SMOKE:-0} == 1 ]]; then
  node "$solution/tests/smoke-post.cjs" publish "$workspace/permalink"
fi
console_url=http://localhost:8090/console/
redirect=$(curl --noproxy '*' --fail --silent --show-error --max-time 10 --output console.html --write-out '%{redirect_url}' "$console_url")
if [[ -n $redirect ]]; then
  [[ $redirect == http://localhost:8090/* ]]
  curl --noproxy '*' --fail --silent --show-error --max-time 10 --output console.html "$redirect"
fi
test -s console.html
test -z "$("${compose[@]}" ps --format json postgres | jq -r '.Publishers[]? | select((.PublishedPort // 0) > 0) | .PublishedPort')"
test "$(sql 'SELECT current_user, rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname = current_user;')" = 'halo|f|f|f'
sql 'CREATE TABLE quickstart_p1_smoke(id integer PRIMARY KEY); INSERT INTO quickstart_p1_smoke VALUES (1);' >/dev/null
printf '%s\n' 'persistent' > data/halo/quickstart-persistence-check

before=$(sha256sum secrets/halo_db_password secrets/postgres_admin_password)
prepare_secrets
test "$before" = "$(sha256sum secrets/halo_db_password secrets/postgres_admin_password)"
mv -- secrets/halo_db_password secrets/test-missing-password
if prepare_secrets >/dev/null 2>&1 || [[ -e secrets/halo_db_password ]]; then
  printf '%s\n' '既有数据库的缺失口令被重新生成。' >&2
  exit 1
fi
mv -- secrets/test-missing-password secrets/halo_db_password

"${compose[@]}" down --timeout 15
start_compose
test "$(sql 'SELECT id FROM quickstart_p1_smoke;')" = 1
test "$(cat data/halo/quickstart-persistence-check)" = 'persistent'
if [[ ${HALO_BROWSER_SMOKE:-0} == 1 ]]; then
  node "$solution/tests/smoke-post.cjs" verify "$workspace/permalink"
fi
printf '%s\n' 'Halo 本地入口、数据库权限、持久化和初始化重入检查通过。'
