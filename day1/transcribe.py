import json, os, sys
from faster_whisper import WhisperModel

AUDIO = "/home/john/repos/youtube/day1/Day1of30.wav"
OUT = "/home/john/repos/youtube/day1"

def fmt_ts(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace('.', ',')

def main():
    try:
        model = WhisperModel("large-v3", device="cuda", compute_type="float16")
        dev = "cuda/float16"
    except Exception as e:
        sys.stderr.write(f"CUDA failed ({e}); falling back to CPU\n")
        model = WhisperModel("large-v3", device="cpu", compute_type="int8")
        dev = "cpu/int8"

    segments, info = model.transcribe(
        AUDIO, language="en", word_timestamps=True,
        vad_filter=True, beam_size=5,
    )

    segs = []
    full = []
    for seg in segments:
        words = [{"w": w.word, "start": round(w.start, 3), "end": round(w.end, 3),
                  "prob": round(w.probability, 3)} for w in (seg.words or [])]
        segs.append({"id": seg.id, "start": round(seg.start, 3),
                     "end": round(seg.end, 3), "text": seg.text.strip(),
                     "words": words})
        full.append(seg.text.strip())

    text = " ".join(full).strip()

    with open(os.path.join(OUT, "transcript.txt"), "w") as f:
        f.write(text + "\n")
    with open(os.path.join(OUT, "transcript.json"), "w") as f:
        json.dump({"device": dev, "duration": info.duration,
                   "language": info.language, "segments": segs}, f, indent=2)
    with open(os.path.join(OUT, "transcript.srt"), "w") as f:
        for i, s in enumerate(segs, 1):
            f.write(f"{i}\n{fmt_ts(s['start'])} --> {fmt_ts(s['end'])}\n{s['text']}\n\n")

    print(f"device={dev} duration={info.duration:.1f}s segments={len(segs)} words={sum(len(s['words']) for s in segs)}")
    print("--- TRANSCRIPT ---")
    print(text)

if __name__ == "__main__":
    main()
