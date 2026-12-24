# First-time setup and recovery

Copy template to a new studio. Use bash scripts/setup.sh there. Set PYTHON to the desired Python 3.12 executable if needed. Run npm ci --legacy-peer-deps in a fresh copy to recover the locked libraries. Upgrading Three.js blindly can remove GTAOPass. Remotion CLI and remotion must match. Use node --import tsx rather than a transient tsx IPC server. A local renderer needs browser launch, WebGL, and permission to bind a localhost port.

The studio virtual environment contains the voice client. Edge requires network access. If it fails, report the error and preserve previous recordings. Never substitute another voice provider silently. An existing recording can be aligned with --audio. WHISPER_MODEL may point at a local faster-whisper model. The cached Edge words shortcut avoids a model download. For mismatched tokens the runner uses Whisper. A changed script invalidates cached timing. Edit an old plan when beats change.

Use RENDER_JOBS=1 for low-memory renders. Preview images use a directory with no file extension. Use a unique slug if the output exists. Run .venv/bin/python scripts/audit.py projects/SLUG out/SLUG.mp4 to inspect an existing finished file without regeneration.
