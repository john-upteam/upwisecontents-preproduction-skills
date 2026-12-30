#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-pull}"
TOPIC="${2:-update-log}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_ROOT"

LOG_FILES=(
  ".agents/skills/upwise-ig-reels-studio/references/completed-topics.md"
  ".agents/skills/konten-ig-stickman/references/completed-episodes.md"
)

if [ "$MODE" = "pull" ]; then
  echo "[sync-log] Menarik log anti-duplikasi terbaru dari origin/main..."
  git pull --rebase --autostash origin main
  echo "[sync-log] Log terbaru sudah tersinkronisasi."
  exit 0
fi

if [ "$MODE" = "push" ]; then
  echo "[sync-log] Menarik pembaruan terbaru sebelum push (rebase)..."
  git pull --rebase --autostash origin main

  for f in "${LOG_FILES[@]}"; do
    if [ -f "$f" ]; then
      git add "$f"
    fi
  done

  if git diff --cached --quiet; then
    echo "[sync-log] Tidak ada perubahan pada file log untuk di-push."
    exit 0
  fi

  git commit -m "log: add ${TOPIC}"
  git push origin main
  echo "[sync-log] Log '${TOPIC}' berhasil di-push ke origin/main!"
  exit 0
fi

echo "Usage: ./sync-log.sh [pull|push] [topic-slug]"
exit 1
