#!/usr/bin/env bash
# Cross-platform dependency installer for the video-to-skill plugin.
# Installs: ffmpeg, faster-whisper (Python), yt-dlp (Python).
#
# Usage:  bash bin/install-deps.sh
# Re-runnable: skips anything already present.

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

ok() { echo -e "${GREEN}[OK]${NC} $1"; }
warn() { echo -e "${YELLOW}[..]${NC} $1"; }
fail() { echo -e "${RED}[!!]${NC} $1"; exit 1; }

# --- detect OS ---
OS="unknown"
case "$(uname -s)" in
  Linux*)  OS="linux" ;;
  Darwin*) OS="mac" ;;
  MINGW*|MSYS*|CYGWIN*) OS="windows" ;;
esac
echo "Detected OS: $OS"

# --- ffmpeg ---
if command -v ffmpeg >/dev/null 2>&1; then
  ok "ffmpeg already installed: $(ffmpeg -version | head -1)"
else
  warn "Installing ffmpeg…"
  case "$OS" in
    mac)
      command -v brew >/dev/null 2>&1 || fail "brew not found. Install from https://brew.sh first."
      brew install ffmpeg
      ;;
    linux)
      if command -v apt >/dev/null 2>&1; then sudo apt update && sudo apt install -y ffmpeg
      elif command -v dnf >/dev/null 2>&1; then sudo dnf install -y ffmpeg
      elif command -v pacman >/dev/null 2>&1; then sudo pacman -S --noconfirm ffmpeg
      else fail "Could not find apt/dnf/pacman. Install ffmpeg manually."
      fi
      ;;
    windows)
      command -v winget >/dev/null 2>&1 || fail "winget not found. Install ffmpeg manually."
      winget install --id=Gyan.FFmpeg -e --silent --accept-source-agreements --accept-package-agreements --scope user
      echo "NOTE: restart your shell so PATH picks up ffmpeg."
      ;;
    *) fail "Unknown OS. Install ffmpeg manually from https://ffmpeg.org/download.html" ;;
  esac
  ok "ffmpeg installed."
fi

# --- python ---
PY=""
for candidate in python3 python; do
  if command -v $candidate >/dev/null 2>&1; then
    PY=$candidate
    break
  fi
done
[ -z "$PY" ] && fail "Python not found. Install Python 3.9+ first."
ok "Python: $($PY --version)"

# --- pip packages ---
pip_install() {
  local pkg="$1"
  if $PY -c "import $2" >/dev/null 2>&1; then
    ok "$pkg already installed."
  else
    warn "Installing $pkg…"
    $PY -m pip install --user "$pkg"
    ok "$pkg installed."
  fi
}

pip_install "faster-whisper" "faster_whisper"
pip_install "yt-dlp" "yt_dlp"

echo ""
ok "All dependencies installed."
echo "First run will download the whisper model (~250 MB for 'small')."
