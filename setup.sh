#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_ROOT"

echo "=== Upwise Pre-Production Skills Setup ==="

# 1. Init submodule doorlessai/explainer-video
if [ -f ".gitmodules" ]; then
  echo "[1/4] Sinkronisasi Git Submodule (doorlessai/explainer-video)..."
  git submodule sync --recursive
  git submodule update --init --recursive --depth 1
elif [ ! -d "external/explainer-video" ]; then
  echo "[1/4] Meng-clone doorlessai/explainer-video ke external/explainer-video..."
  mkdir -p external
  git clone --depth 1 https://github.com/doorlessai/explainer-video.git external/explainer-video
fi

# 2. Sync skill explainer-video ke .agents/skills/explainer-video
if [ -d "external/explainer-video/skills/explainer-video" ]; then
  echo "[2/4] Menyinkronkan skill explainer-video ke .agents/skills/explainer-video..."
  rm -rf .agents/skills/explainer-video
  cp -R external/explainer-video/skills/explainer-video .agents/skills/explainer-video
else
  echo "WARNING: external/explainer-video/skills/explainer-video tidak ditemukan."
fi

# 3. Install Node dependencies for doorlessai/explainer-video
if command -v npm >/dev/null 2>&1; then
  echo "[3/4] Menginstal dependensi Node di external/explainer-video..."
  (cd external/explainer-video && npm install)
else
  echo "WARNING: npm tidak ditemukan. Lewati npm install untuk explainer-video."
fi

# 4. Verify Python / uv for apissaj/humanizer-id & konten-ig-stickman
echo "[4/4] Memverifikasi runtime Python (humanizer-id & stickman validator)..."
if command -v uv >/dev/null 2>&1; then
  uv run --no-project python .agents/skills/humanizer-id/scripts/audit.py --help | head -n 3
  uv run --no-project python .agents/skills/konten-ig-stickman/scripts/validate_stickman_pack.py --help | head -n 3
elif command -v python3 >/dev/null 2>&1; then
  python3 .agents/skills/humanizer-id/scripts/audit.py --help | head -n 3
  python3 .agents/skills/konten-ig-stickman/scripts/validate_stickman_pack.py --help | head -n 3
else
  echo "WARNING: uv / python3 tidak ditemukan."
fi

echo ""
echo "Setup selesai! Semua skill di .agents/skills siap digunakan."
