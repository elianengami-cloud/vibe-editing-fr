#!/usr/bin/env bash
# Installation en une commande — Vibe Editing, édition française.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
PLUG="$DIR/plugins/vibe-editing"
echo "== Installation de Vibe Editing =="
if command -v brew >/dev/null 2>&1; then
  echo "Installation des outils via Homebrew (ffmpeg, tesseract + français, yt-dlp, rclone)..."
  brew install ffmpeg tesseract tesseract-lang yt-dlp rclone || true
elif command -v apt-get >/dev/null 2>&1; then
  echo "Installation des outils via apt (ffmpeg, tesseract + français, rclone)..."
  sudo apt-get install -y ffmpeg tesseract-ocr tesseract-ocr-fra rclone || true
else
  echo "!! Ni Homebrew ni apt. Sur Mac, installe Homebrew (https://brew.sh) puis relance."
  echo "   Sinon installe ffmpeg toi-même ; le diagnostic te dira ce qui manque."
fi
echo "Préparation de l'environnement Python..."
cd "$PLUG"
python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo ""
echo "Diagnostic..."
python3 "$PLUG/doctor.py" || true
echo ""
echo "Étapes suivantes :"
echo "  1) Ouvre ce dossier dans Claude Code et dis : Installe Vibe Editing pour moi"
echo "  2) Puis : Fais des clips à partir de cette vidéo : <ton lien>"
