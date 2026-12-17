#!/usr/bin/env bash
# LMS-FSTU skill: bitta buyruq bilan o'rnatish (Linux/macOS)
set -e
cd "$(dirname "$0")"

echo "=== LMS-FSTU skill: o'rnatish ==="

PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo "XATO: Python topilmadi. Python 3.10+ o'rnating."
  exit 1
fi

echo "Python: $PY"
"$PY" -m pip install -r requirements.txt

if ! command -v google-chrome >/dev/null 2>&1 && [ ! -d "/Applications/Google Chrome.app" ]; then
  echo "Chrome topilmadi. Chromium o'rnatilmoqda..."
  "$PY" -m playwright install chromium
fi

echo "=== Sozlash: login, parol, obuna kaliti ==="
"$PY" scripts/lms_setup.py

echo "=== TAYYOR ==="
echo "Endi: $PY scripts/lms_open.py"
echo "      $PY scripts/lms_read.py 16171"
