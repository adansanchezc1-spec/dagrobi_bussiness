#!/usr/bin/env bash
# Bootstrap idempotente para Google Cloud Compute Engine (Debian 13 / Ubuntu 24.04 LTS)
# Instala Docker Engine, Docker Compose v2, firewall UFW y backups diarios de PostgreSQL.
#
# Uso en la VM:
#   chmod +x infra/gcp/bootstrap_vm.sh
#   sudo ./infra/gcp/bootstrap_vm.sh

set -euo pipefail

APP_DIR="${APP_DIR:-/opt/dagrobi}"
BACKUP_DIR="${BACKUP_DIR:-/opt/dagrobi-backups}"
TARGET_USER="${SUDO_USER:-$USER}"

echo "==> [1/5] Actualizando paquetes base del sistema..."
apt-get update -y
apt-get install -y ca-certificates curl git ufw gnupg lsb-release unattended-upgrades python3

echo "==> [2/5] Instalando Docker Engine y Docker Compose plugin..."
if ! command -v docker >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sh
fi
systemctl enable --now docker
if id "$TARGET_USER" >/dev/null 2>&1; then
  usermod -aG docker "$TARGET_USER"
fi

echo "==> [3/5] Configurando firewall UFW (SSH 22, HTTP 80, HTTPS 443)..."
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 443/udp
ufw --force enable

echo "==> [4/5] Preparando carpetas de aplicación y backups..."
mkdir -p "$APP_DIR" "$BACKUP_DIR"
chown -R "$TARGET_USER:$TARGET_USER" "$APP_DIR" "$BACKUP_DIR"

echo "==> [5/5] Programando backup diario de PostgreSQL (03:00 UTC, retención 14 días)..."
cat >/usr/local/bin/dagrobi-pg-backup.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
APP_DIR="/opt/dagrobi"
BACKUP_DIR="/opt/dagrobi-backups"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
DUMP_FILE="${BACKUP_DIR}/dagrobi_${STAMP}.dump"
cd "$APP_DIR"
BACKUP_BUCKET="$(sed -n 's/^BACKUP_BUCKET=//p' .env | tail -n 1)"
BACKUP_DATABASE_MODE="$(sed -n 's/^BACKUP_DATABASE_MODE=//p' .env | tail -n 1)"
if [[ -z "${BACKUP_BUCKET:-}" || "${BACKUP_BUCKET}" == "your-dagrobi-backups-bucket" ]]; then
  echo "BACKUP_BUCKET must name a Cloud Storage bucket; refusing to keep the only backup on this VM." >&2
  exit 1
fi
if [[ -z "${BACKUP_DATABASE_MODE:-}" ]]; then BACKUP_DATABASE_MODE="local"; fi
if [[ "$BACKUP_DATABASE_MODE" == "cloudsql" ]]; then
  # Use the PostgreSQL client image on the Compose network; Cloud SQL Proxy is already running.
  docker compose -f docker-compose.yml -f docker-compose.prod.yml -f infra/docker-compose.gcp.yml \
    run --rm --no-deps postgres pg_dump \
    -h cloud-sql-proxy -p 5432 -U "${CLOUD_SQL_USER:-dagrobi_app}" \
    -d "${CLOUD_SQL_DB:-dagrobi_prod}" -Fc > "$DUMP_FILE"
elif [[ "${BACKUP_DATABASE_MODE:-local}" == "local" ]]; then
  docker compose -f docker-compose.yml -f docker-compose.prod.yml exec -T postgres \
    pg_dump -U "${POSTGRES_USER:-agrostats}" -d "${POSTGRES_DB:-agrostats}" -Fc > "$DUMP_FILE"
else
  echo "BACKUP_DATABASE_MODE must be 'local' or 'cloudsql'." >&2
  exit 1
fi
test -s "$DUMP_FILE"
BUCKET="${BACKUP_BUCKET#gs://}"
ACCESS_TOKEN="$(curl -fsS -H 'Metadata-Flavor: Google' \
  'http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')"
curl -fsS -X POST \
  "https://storage.googleapis.com/upload/storage/v1/b/${BUCKET}/o?uploadType=media&name=dagrobi/${STAMP}.dump" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -H 'Content-Type: application/octet-stream' \
  --data-binary "@${DUMP_FILE}" >/dev/null
find "$BACKUP_DIR" -name "dagrobi_*.dump" -type f -mtime +14 -delete
EOF
chmod +x /usr/local/bin/dagrobi-pg-backup.sh

cat >/etc/cron.d/dagrobi-pg-backup <<'EOF'
0 3 * * * root /usr/local/bin/dagrobi-pg-backup.sh >> /var/log/dagrobi-backup.log 2>&1
EOF
chmod 644 /etc/cron.d/dagrobi-pg-backup

echo ""
echo "Bootstrap completado."
echo "Siguiente paso: cierra esta sesión SSH, vuelve a entrar y despliega en ${APP_DIR} con:"
echo "  docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build --remove-orphans"
