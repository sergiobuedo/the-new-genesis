#!/usr/bin/env bash
# ==============================================================================
# The New Genesis (Project Universe XXV) — One-Command 24/7 Cloud VPS Installer
# Target: Ubuntu 24.04 LTS on Hetzner Cloud CX33 (4 vCPU, 8 GB RAM, 80 GB NVMe)
# Usage:  curl -fsSL https://raw.githubusercontent.com/sergiobuedo/the-new-genesis/main/deploy/vps_setup.sh | sudo bash -s -- api.agobac-ia.es
# ==============================================================================
set -euo pipefail

DOMAIN="${1:-api.agobac-ia.es}"
APP_DIR="/opt/the-new-genesis"

echo "=== [1/5] Installing Docker, Git, and Caddy (auto-HTTPS) ==="
apt-get update -qq
apt-get install -y -qq ca-certificates curl git gnupg lsb-release debian-keyring debian-archive-keyring apt-transport-https

if ! command -v docker >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sh
fi
systemctl enable --now docker

if ! command -v caddy >/dev/null 2>&1; then
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list >/dev/null
  apt-get update -qq
  apt-get install -y -qq caddy
fi

echo "=== [2/5] Cloning / updating sergiobuedo/the-new-genesis ==="
if [ -d "$APP_DIR/.git" ]; then
  git -C "$APP_DIR" pull --ff-only
else
  git clone https://github.com/sergiobuedo/the-new-genesis.git "$APP_DIR"
fi

echo "=== [3/5] Importing latest Year 104+ checkpoint from live-telemetry ==="
mkdir -p "$APP_DIR/chronicles"
TMP_TELEM="$(mktemp -d)"
if git clone --depth 1 --branch live-telemetry https://github.com/sergiobuedo/the-new-genesis.git "$TMP_TELEM" 2>/dev/null; then
  cp -rf "$TMP_TELEM/chronicles/"* "$APP_DIR/chronicles/" 2>/dev/null || true
  echo "Imported existing longitudinal checkpoint seamlessly."
else
  echo "No live-telemetry branch found; starting fresh genesis."
fi
rm -rf "$TMP_TELEM"

echo "=== [4/5] Configuring Caddy HTTPS reverse proxy for ${DOMAIN} ==="
cat >/etc/caddy/Caddyfile <<EOF
${DOMAIN} {
    encode gzip
    reverse_proxy 127.0.0.1:8000 {
        flush_interval -1
    }
}
EOF
systemctl enable --now caddy
systemctl reload caddy

echo "=== [5/5] Launching 24/7 Universe XXV + Ollama qwen2.5:1.5b Docker stack ==="
cd "$APP_DIR"
docker compose up -d --build

echo ""
echo "========================================================================="
echo "  The New Genesis (v5.0-protocol) is LIVE 24/7!"
echo "  HTTPS API & WebSocket: https://${DOMAIN}"
echo "  Local health check:    curl http://127.0.0.1:8000/api/state"
echo "  Logs:                  docker compose -f ${APP_DIR}/docker-compose.yml logs -f"
echo "========================================================================="
