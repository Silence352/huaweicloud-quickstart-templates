#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

retry() {
  local attempt
  for attempt in 1 2 3; do
    if "$@"; then return 0; fi
    if (( attempt < 3 )); then sleep "$((attempt * 15))"; fi
  done
  return 1
}

install_runtime() {
  if ! command -v docker >/dev/null || ! docker compose version >/dev/null || ! command -v openssl >/dev/null; then
    local -a apt=(apt-get -o Acquire::http::Timeout=15 -o Acquire::https::Timeout=15 -o DPkg::Lock::Timeout=30)
    retry timeout --kill-after=10s 240s "${apt[@]}" update
    retry timeout --kill-after=10s 360s env DEBIAN_FRONTEND=noninteractive "${apt[@]}" install -y --no-install-recommends \
      ca-certificates curl docker.io docker-compose-v2 openssl
  fi
  docker compose version >/dev/null
  command -v openssl >/dev/null
  systemctl enable --now docker
}

write_postgres_init() {
  cat > "$1" <<'POSTGRES_INIT'
DO $$
DECLARE
  app_password text := btrim(pg_read_file('/run/secrets/halo_db_password'), E'\n\r');
BEGIN
  IF app_password !~ '^[0-9a-f]{64}$' THEN
    RAISE EXCEPTION 'Invalid Halo database password file';
  END IF;
  EXECUTE format('CREATE ROLE halo LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD %L', app_password);
END
$$;
ALTER DATABASE halo OWNER TO halo;
POSTGRES_INIT
  chmod 0444 "$1"
}

prepare_secrets() {
  local secret file mode secret_tmp
  for secret in halo_db_password postgres_admin_password; do
    file="secrets/$secret"
    if [[ -s $file ]]; then continue; fi
    if [[ -d data/postgres && -n $(find data/postgres -mindepth 1 -maxdepth 1 -print -quit) ]]; then
      printf '%s\n' '[halo] 已有数据库文件但缺少原数据库凭据，请从备份恢复' >&2
      return 1
    fi
    mode=0400
    if [[ $secret == halo_db_password ]]; then mode=0444; fi
    secret_tmp=$(mktemp 'secrets/.db-password.XXXXXX')
    if ! openssl rand -hex 32 > "$secret_tmp" || ! chmod "$mode" "$secret_tmp" || ! mv -- "$secret_tmp" "$file"; then
      rm -f -- "$secret_tmp"
      return 1
    fi
  done
}

write_compose() {
  cat <<'QUICKSTART_HALO_COMPOSE'
services:
  postgres:
    image: docker.io/library/postgres:17.12-bookworm@sha256:b05ed042e6779f57c6a9b67eb475035c254a7ac8b6dfb1280491aa5bd83da3b8
    restart: unless-stopped
    mem_limit: 768m
    logging:
      driver: json-file
      options:
        max-size: '10m'
        max-file: '3'
    environment:
      POSTGRES_DB: halo
      POSTGRES_PASSWORD_FILE: /run/secrets/postgres_admin_password
      POSTGRES_INITDB_ARGS: --auth-host=scram-sha-256
    secrets:
      - postgres_admin_password
      - halo_db_password
    volumes:
      - ./data/postgres:/var/lib/postgresql/data
      - ./postgres-init.sql:/docker-entrypoint-initdb.d/10-halo.sql:ro
    healthcheck:
      test: [CMD, pg_isready, -h, 127.0.0.1, -U, halo, -d, halo]
      interval: 10s
      timeout: 5s
      retries: 12
  halo:
    image: docker.io/halohub/halo:2.28.1@sha256:394132be9231b0a12c44c91a3394b97016e8a449a50cb8af810f18ec1f0a7f36
    restart: unless-stopped
    mem_limit: 2g
    logging:
      driver: json-file
      options:
        max-size: '10m'
        max-file: '3'
    depends_on:
      postgres:
        condition: service_healthy
    environment:
      SPRING_R2DBC_URL: r2dbc:pool:postgresql://postgres/halo
      SPRING_R2DBC_USERNAME: halo
      SPRING_CONFIG_IMPORT: 'configtree:/run/secrets/'
      SPRING_SQL_INIT_PLATFORM: postgresql
      HALO_EXTERNAL_URL: http://localhost:8090
      JAVA_TOOL_OPTIONS: -Xmx1152m
    secrets:
      - source: halo_db_password
        target: spring.r2dbc.password
    volumes:
      - ./data/halo:/root/.halo2
    ports:
      - '127.0.0.1:8090:8090'
    healthcheck:
      test: [CMD, curl, --fail, --silent, --show-error, 'http://127.0.0.1:8090/actuator/health/readiness']
      start_period: 60s
      interval: 10s
      timeout: 5s
      retries: 18
secrets:
  postgres_admin_password:
    file: ./secrets/postgres_admin_password
  halo_db_password:
    file: ./secrets/halo_db_password
QUICKSTART_HALO_COMPOSE
}

deploy_halo() (
  local workdir=/var/lib/quickstart-halo
  local compose_tmp='' sql_tmp=''
  trap 'if [[ -n $compose_tmp ]]; then rm -f -- "$compose_tmp"; fi; if [[ -n $sql_tmp ]]; then rm -f -- "$sql_tmp"; fi' EXIT
  trap 'printf "[halo] 初始化失败，脚本行号 %s\n" "$LINENO" >&2' ERR

  if [[ $EUID -ne 0 || $(uname -m) != x86_64 ]]; then
    printf '%s\n' '[halo] 需要 x86_64 Ubuntu 24.04 及 root 权限' >&2
    exit 1
  fi
  # shellcheck source=/dev/null
  source /etc/os-release
  if [[ ${ID:-} != ubuntu || ${VERSION_ID:-} != 24.04 ]]; then
    printf '%s\n' '[halo] 仅支持 Ubuntu 24.04 镜像' >&2
    exit 1
  fi

  install -d -m 0700 "$workdir" "$workdir/secrets" "$workdir/data"
  cd "$workdir"
  exec 9>bootstrap.lock
  flock -w 30 9
  compose_tmp=$(mktemp "$workdir/.compose.XXXXXX")
  write_compose > "$compose_tmp"
  install_runtime
  prepare_secrets
  sql_tmp=$(mktemp "$workdir/.postgres-init.XXXXXX")
  write_postgres_init "$sql_tmp"
  mv -- "$sql_tmp" postgres-init.sql
  sql_tmp=''

  local -a compose=(docker compose --env-file /dev/null --project-name quickstart-halo --project-directory "$workdir")
  "${compose[@]}" --file "$compose_tmp" config --quiet
  mv -- "$compose_tmp" compose.yaml
  compose_tmp=''
  retry timeout --kill-after=10s 600s "${compose[@]}" --file compose.yaml pull
  timeout --kill-after=10s 310s "${compose[@]}" --file compose.yaml up --pull never -d --wait --wait-timeout 300
  printf '%s\n' '[halo] Compose 健康检查已通过'
)

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
  deploy_halo
fi
