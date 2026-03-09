#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DESKTOP_FILE="${HOME}/.config/autostart/voiceflow-linux.desktop"
VENV_DIR="${SCRIPT_DIR}/.venv"

sudo apt update
sudo apt install -y python3 python3-pip python3-venv python3-tk portaudio19-dev ffmpeg

python3 -m venv "${VENV_DIR}"
"${VENV_DIR}/bin/python" -m pip install --upgrade pip
"${VENV_DIR}/bin/python" -m pip install -r "${SCRIPT_DIR}/requirements.txt"

mkdir -p "${HOME}/.config/autostart"
cat > "${DESKTOP_FILE}" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=VoiceFlow Linux
Comment=Offline push-to-talk dictation for Linux
Exec=${VENV_DIR}/bin/python ${SCRIPT_DIR}/main.py
Path=${SCRIPT_DIR}
Terminal=false
X-GNOME-Autostart-enabled=true
EOF

printf '\nInstalled dependencies and created %s\n' "${DESKTOP_FILE}"
printf 'Launch with: %s/bin/python %s/main.py\n' "${VENV_DIR}" "${SCRIPT_DIR}"
