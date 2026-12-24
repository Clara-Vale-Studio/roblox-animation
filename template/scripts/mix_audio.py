"""Voice + music bed + sound effects, mixed to one file that stops dead at the end of speech.

usage: python mix_audio.py <narration.wav> <words.json> <out.wav> [--music music.wav] [--sounds sounds.json] [--bed-db 8] [--sfx-dir sfx]

- words.json comes from align.py (it holds the end of speech); sounds.json comes from build-video.ts.
- Without --music, there is no music.
- Sounds use local recordings. Legacy hit and whoosh map to bundled pop_b and whoosh_air.
  A sound with "dur" is a background layer (rain, fire): the file is looped for that long, in step with the
  video's clock so it runs on unbroken across cuts. "gain" is in dB (0 = default level for its kind).
Music starts and stops with detected speech, without a fade."""
import argparse, json, subprocess, wave
import numpy as np, imageio_ffmpeg

SR = 48000
ap = argparse.ArgumentParser()
ap.add_argument("narration"); ap.add_argument("words"); ap.add_argument("out")
ap.add_argument("--music"); ap.add_argument("--sounds"); ap.add_argument("--bed-db", type=float, default=8.0); ap.add_argument("--sfx-dir", default="sfx")
a = ap.parse_args()

def load(path):
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

end = json.load(open(a.words, encoding="utf-8"))["speech_end"]
n = int(end * SR)
voice = load(a.narration)[:n]; voice = np.pad(voice, (0, n - len(voice)))
if a.music:
    from music_sync import score_for_voice
    bed = score_for_voice(voice, load(a.music)[:,None])[:,0]
else:
    bed = np.zeros(n, np.float32)
rms = lambda x: float(np.sqrt((x[np.abs(x) > 1e-4] ** 2).mean() + 1e-12))
if not np.any(np.abs(voice)>0.001): raise SystemExit("Narration is silent")
voice *= 0.25 / rms(voice)                      # voice to about -12 dBFS RMS while speaking
if a.music: bed *= (0.25 / rms(bed)) * 10 ** (-a.bed_db / 20)

fx = np.zeros(n, np.float32); count = 0
if a.sounds:
    import os
    files = {}
    def clip(kind):
        if kind not in files:
            path = os.path.join(a.sfx_dir, kind + ".wav")
            if not os.path.exists(path): raise SystemExit(f"sound '{kind}': no such built-in sound and no file {path}")
            files[kind] = load(path)
        return files[kind]
    ONE_SHOT_PEAK, LAYER_RMS = 0.30, 0.25 * 10 ** (-16 / 20)        # one-shots peak a little under the voice; layers sit 16 dB under it
    for s in json.load(open(a.sounds, encoding="utf-8")):
        i0 = int(s["t"] * SR); g = 10 ** (s.get("gain", 0) / 20)
        if i0 >= n: continue                                         # nothing sounds after the dead stop
        kind = {"hit":"pop_b","whoosh":"whoosh_air"}.get(s["type"],s["type"])
        if s.get("dur"):                                           # background layer, looped in step with the clock
            c = clip(kind); d = int(s["dur"] * SR); idx = (i0 + np.arange(d)) % len(c)
            w = c[idx] * (LAYER_RMS / rms(c)) * g
            f = min(d // 2, int(0.04 * SR)); w[:f] *= np.linspace(0, 1, f); w[-f:] *= np.linspace(1, 0, f)
        else:
            c = clip(kind); w = c * (ONE_SHOT_PEAK / max(1e-6, np.abs(c).max())) * g
        w = w[: n - i0]; fx[i0:i0 + len(w)] += w; count += 1
fx = np.tanh(fx / 0.45) * 0.45                       # loud effects are squashed instead of pulling the whole mix down
mix = voice + bed + fx
over = np.abs(mix) > 0.7                              # untouched below 0.7; only the rare peaks above it are rounded off, so the voice keeps its level
mix[over] = np.sign(mix[over]) * (0.7 + 0.27 * np.tanh((np.abs(mix[over]) - 0.7) / 0.27))
with wave.open(a.out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print(f"wrote {a.out}: {n / SR:.2f} s, bed {a.bed_db} dB under the voice, {count} sounds, {'music file' if a.music else 'no music'}")
