#!/bin/bash
# installs only the free Kokoro voice and its official model files, and checks them
set -e
mkdir -p ~/kokoro && cd ~/kokoro
[ -d venv ] || python3 -m venv venv
./venv/bin/pip install -q kokoro-onnx==0.6.1
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f voices-v1.0.bin ] || curl -fsSLO $B/voices-v1.0.bin
[ -f kokoro-v1.0.onnx ] || curl -fsSLO $B/kokoro-v1.0.onnx
sha256sum -c - <<X
bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d  voices-v1.0.bin
7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5  kokoro-v1.0.onnx
X
echo voice ready
