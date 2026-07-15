#!/usr/bin/env bash
# ──────────────────────────────────────────────────
# Bangla News Aggregator — EC2 user-data setup
#
# Terraform provisions this via templatefile().
# Runs as root on first boot. Sets up everything
# needed before GitHub Actions takes over deploys.
# ──────────────────────────────────────────────────
set -euo pipefail
exec > /var/log/bangla-news-setup.log 2>&1  # Log everything for debugging

REPO_URL="${repo_url}"
APP_DIR="/opt/bangla-news"
DATA_DIR="/data"

echo "=== $(date): Starting setup ==="

echo "=== Installing system packages ==="
apt-get update -qq
apt-get install -y -qq python3 python3-pip python3-venv nginx git

echo "=== Cloning repository: $REPO_URL ==="
git clone "$REPO_URL" "$APP_DIR"
git config --global --add safe.directory "$APP_DIR"
chown -R ubuntu:ubuntu "$APP_DIR"

echo "=== Setting up data directory ==="
mkdir -p "$DATA_DIR"

echo "=== Configuring pip for CPU-only PyTorch ==="
mkdir -p /root/.config/pip
cat > /root/.config/pip/pip.conf << 'PIPCONF'
[global]
extra-index-url = https://download.pytorch.org/whl/cpu
PIPCONF

echo "=== Installing Python dependencies ==="
cd "$APP_DIR"
pip install -r requirements.txt

echo "=== Pre-downloading embedding model (~500MB) ==="
python3 -c "
from sentence_transformers import SentenceTransformer
print('Downloading model (one-time)...')
SentenceTransformer('intfloat/multilingual-e5-small')
print('Model cached.')
"

echo "=== Initializing database ==="
export BNEWS_DB_PATH="$DATA_DIR/articles.db"
export BNEWS_LOG_FILE="$DATA_DIR/runs.log"
python3 -c "import db; db.init_db(); print('Database ready.')"

echo "=== Running first ingestion ==="
python3 ingest.py || echo "WARNING: first ingest had errors (network may be settling)"

echo "=== Running first clustering ==="
python3 cluster.py || echo "WARNING: first clustering had errors"

echo "=== Installing systemd service ==="
cp "$APP_DIR/scripts/bangla-news.service" /etc/systemd/system/
systemctl daemon-reload
systemctl enable bangla-news
systemctl start bangla-news

echo "=== Configuring nginx ==="
cp "$APP_DIR/nginx.conf" /etc/nginx/sites-available/bangla-news
ln -sf /etc/nginx/sites-available/bangla-news /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
systemctl restart nginx

echo "=== Adding cron job (ingest + cluster every 30 min) ==="
( crontab -l 2>/dev/null || true
  echo "*/30 * * * * cd $APP_DIR && BNEWS_DB_PATH=$DATA_DIR/articles.db BNEWS_LOG_FILE=$DATA_DIR/runs.log bash -c 'python3 ingest.py && python3 cluster.py'"
) | crontab -

echo "=== $(date): Setup complete ==="
echo "Instance is live at http://$(curl -s http://checkip.amazonaws.com)"
echo "Health dashboard at http://$(curl -s http://checkip.amazonaws.com)/health"
