# Contributing

Thanks for contributing to VoiceFlow Linux.

## Development expectations

- Keep the project offline-first.
- Optimize for low-latency dictation instead of batch transcription.
- Preserve the top-level script layout unless a refactor clearly improves usability.
- Document Linux-specific behavior changes in `README.md`.

## Local workflow

```bash
python -m compileall .
python main.py
```

## Pull requests

- Explain the user-facing change.
- Include validation steps.
- Note hardware details for latency or GPU-related changes.
- Avoid committing virtual environments, logs, or downloaded model files.
