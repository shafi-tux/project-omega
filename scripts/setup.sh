#!/usr/bin/env bash
# ──────────────────────────────────────────────────
# Bangla News Aggregator — EC2 user-data setup
#
# Passed to Terraform as the EC2 user_data script.
# Runs ONCE when the instance boots for the first time.
# Clones the repo, installs everything, starts services.
#
# Terraform should template the REPO_URL variable:
#   REPO_URL = "https://github.com/<user>/<repo>.git"
# ──────────────────────────────────────────────────
set -euo pipefail

APP_DIR="/opt/bangla-news"
DATA_DIR="/data"
REPO_URL="${REPO_URL:-}"   # Set by Terraform template

if [ -z "$REPO_URL" ]; then
    echo "FATAL: REPO_URL is not set. Terraform should template this variable."
    exit 1
fi

echo "=== Installing system packages ==="
apt-get update -qq
apt-get install -y -qq python3 python3-pip python3-venv nginx git

echo "=== Cloning repository ==="
git clone "$REPO_URL" "$APP_DIR"
git config --global --add safe.directory "$APP_DIR"
chown -R ubuntu:ubuntu "$APP_DIR"

echo "=== Setting up data directory ($DATA_DIR) ==="
mkdir -p "$DATA_DIR"

echo "=== Configuring pip for CPU-only PyTorch ==="
mkdir -p ~/.config/pip
cat > ~/.config/pip/pip.conf << 'PIPCONF'
[global]
extra-index-url = https://download.pytorch.org/whl/cpu
PIPCONF

echo "=== Installing Python dependencies ==="
cd "$APP_DIR"
pip install -r requirements.txt

echo "=== Pre-downloading embedding model (~500MB, one-time) ==="
python3 -c "
from sentence_transformers import SentenceTransformer
print('Downloading model...')
SentenceTransformer('intfloat/multilingual-e5-small')
print('Model cached in ~/.cache/huggingface/')
"

echo "=== Initializing database ==="
export BNEWS_DB_PATH="$DATA_DIR/articles.db"
export BNEWS_LOG_FILE="$DATA_DIR/runs.log"
python3 -c "import db; db.init_db(); print('Database ready.')"

echo "=== Running first ingestion ==="
python3 ingest.py || echo "WARNING: first ingest had errors (network may not be ready)"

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

echo ""
echo "=============================================="
echo " Setup complete."
echo " Repo: $APP_DIR  |  Data: $DATA_DIR"
echo " Health: http://<instance-ip>/health"
echo " GitHub Actions (deploy.yml) handles updates."
echo "=============================================="
