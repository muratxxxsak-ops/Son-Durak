#!/bin/bash
# Prepares a fresh session to render Apartman 13 episodes.
# Usage: bash studio/apt13/setup.sh   (run from the son-durak repo root)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
if [ ! -e /home/claude/apt13 ]; then ln -s "$HERE" /home/claude/apt13; fi
mkdir -p /home/claude/sondurak/koy && cp "$HERE/art.py" /home/claude/sondurak/koy/art.py
python3 -c "import edge_tts, cv2, numpy, PIL, scipy" && echo "setup ok"
