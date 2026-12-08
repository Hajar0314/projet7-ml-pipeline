#!/usr/bin/env bash
# Prepare les donnees et les permissions (volumes montes dans Docker, utilisateur airflow uid 50000)
set -e
python3 scripts/generate_data.py
mkdir -p data/staging reports logs
chmod -R 777 data reports logs
echo "Setup termine. Lancez : docker compose build && docker compose up -d"
