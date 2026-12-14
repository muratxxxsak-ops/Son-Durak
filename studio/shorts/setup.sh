#!/bin/bash
# Prepare a fresh session for the Shorts engine. Run from repo root: bash studio/shorts/setup.sh
set -e
pip install --break-system-packages -q edge-tts opencv-python-headless numpy pillow scipy kokoro-onnx soundfile >/dev/null 2>&1 || true
python3 -c "import edge_tts, numpy, PIL, scipy" && which ffmpeg >/dev/null && echo "shorts setup ok"
