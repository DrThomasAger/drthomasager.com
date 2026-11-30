"""Transcribes Mushika's recordings, newest first, into transcripts\ beside this file.

Whisper large-v3 through faster-whisper, int8_float16 so it fits beside the
llama-server on the GPU, with the voice activity settings Mahodara measured
(speech_pad_ms 2200, min_silence_duration_ms 4444). A transcript already
written is kept and not made again. Run with the venv-whisperx python.
"""
import sys, time
from pathlib import Path
from faster_whisper import WhisperModel

SRC = Path(r"C:\Users\hanjo\Claude\Projects\Transcribe Voice Memos\Data\Channels\pixel-inbox\~\Recordings")
OUT = Path(__file__).resolve().parent / "transcripts"; OUT.mkdir(exist_ok=True)
SINCE = time.mktime(time.strptime(sys.argv[1] if len(sys.argv) > 1 else "2026-10-15", "%Y-%m-%d"))

files = sorted((f for f in SRC.glob("*.m4a") if f.stat().st_mtime >= SINCE),
               key=lambda f: f.stat().st_mtime, reverse=True)
print("recordings", len(files), flush=True)
model = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")

def stamp(s):
    return "%d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)

for f in files:
    dest = OUT / (f.stem + ".txt")
    if dest.exists():
        print("kept", f.name, flush=True); continue
    t0 = time.time()
    segs, info = model.transcribe(str(f), beam_size=1, vad_filter=True,
                                  vad_parameters={"speech_pad_ms": 2200, "min_silence_duration_ms": 4444})
    lines = ["[%s] %s" % (stamp(s.start), s.text.strip()) for s in segs]
    tmp = dest.with_suffix(".part")
    tmp.write_text("%s\nlanguage %s, %.0f s of audio\n\n%s\n" % (f.name, info.language, info.duration, "\n".join(lines)),
                   encoding="utf-8")
    tmp.replace(dest)
    print("wrote %s, %.0f s audio in %.0f s" % (f.name, info.duration, time.time() - t0), flush=True)
