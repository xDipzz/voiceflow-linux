# VoiceFlow Linux

Offline voice typing for Linux using `faster-whisper`.

## Start

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv python3-tk portaudio19-dev ffmpeg
git clone https://github.com/your-name/voiceflow-linux.git
cd voiceflow-linux
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Use

- Launch `python main.py`
- Hold `Space + V` to record
- Release to transcribe and type into the active window
