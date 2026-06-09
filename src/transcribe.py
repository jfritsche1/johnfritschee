#!/usr/bin/env python3
"""Transcribe a day's video for the 30-video challenge.

Reusable across every day — pass the day number (or an explicit source/out path).
Reads audio DIRECTLY from the source .mp4 (faster-whisper decodes it via PyAV), so
NO intermediate .wav is written into the repo. Writes only text artifacts:
transcript.txt / transcript.json / transcript.srt into the day's folder.

Usage:
    python src/transcribe.py 8
    python src/transcribe.py --source /path/Day8of30.mp4 --out day8

Env note (RTX 4060 machine): faster-whisper's CTranslate2 needs the bundled NVIDIA
libs on LD_LIBRARY_PATH. Run via `src/run.sh` which sets that up, or see MEMORY.md.
"""
import argparse, json, os, sys

# Source footage lives on the external Storage1 disk, not in the repo.
SOURCE_DIR = "/media/john/Storage1/johnfritschee"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fmt_ts(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace('.', ',')


def dedupe_loops(words, zero_eps=0.02, max_gap=2, max_span=1.5):
    """Strip faster-whisper repetition hallucinations.

    When the model loops a phrase back-to-back, it collapses the hallucinated
    copies onto a single timestamp, so they show up as a contiguous run of
    (near-)zero-duration words. We find each such run — allowing a couple of
    short non-zero words trapped inside the collapse — and drop it, provided the
    whole run advances time by < max_span seconds (real speech never does) and
    contains >= 2 zero-duration words (so a lone glitch word is left alone). The
    genuine, properly-timed utterance is always kept.
    """
    n = len(words)
    is_zero = [(w["end"] - w["start"]) <= zero_eps for w in words]
    remove, i = set(), 0
    while i < n:
        if not is_zero[i]:
            i += 1
            continue
        last_zero, k = i, i + 1
        while k < n and (is_zero[k] or k - last_zero <= max_gap):
            if is_zero[k]:
                last_zero = k
            k += 1
        zeros = sum(is_zero[j] for j in range(i, last_zero + 1))
        span = words[last_zero]["end"] - words[i]["start"]
        if zeros >= 2 and span <= max_span:
            remove.update(range(i, last_zero + 1))
        i = last_zero + 1
    return [w for idx, w in enumerate(words) if idx not in remove]


def transcribe(source, out_dir):
    from faster_whisper import WhisperModel
    try:
        model = WhisperModel("large-v3", device="cuda", compute_type="float16")
        dev = "cuda/float16"
    except Exception as e:
        sys.stderr.write(f"CUDA failed ({e}); falling back to CPU\n")
        model = WhisperModel("large-v3", device="cpu", compute_type="int8")
        dev = "cpu/int8"

    segments, info = model.transcribe(
        source, language="en", word_timestamps=True, vad_filter=True, beam_size=5,
    )

    # Flatten to a single word stream, clean loops, then rebuild segments.
    flat = []
    for seg in segments:
        for w in (seg.words or []):
            flat.append({"w": w.word, "start": round(w.start, 3),
                         "end": round(w.end, 3), "prob": round(w.probability, 3)})
    raw_count = len(flat)
    flat = dedupe_loops(flat)
    removed = raw_count - len(flat)

    # Re-segment on sentence-ending punctuation so transcript.json stays readable.
    segs, cur = [], []
    for w in flat:
        cur.append(w)
        if w["w"].strip().endswith((".", "!", "?")):
            segs.append(cur); cur = []
    if cur:
        segs.append(cur)
    segments_out = [{"id": i, "start": c[0]["start"], "end": c[-1]["end"],
                     "text": "".join(x["w"] for x in c).strip(), "words": c}
                    for i, c in enumerate(segs)]

    os.makedirs(out_dir, exist_ok=True)
    text = " ".join(s["text"] for s in segments_out).strip()
    with open(os.path.join(out_dir, "transcript.txt"), "w") as f:
        f.write(text + "\n")
    with open(os.path.join(out_dir, "transcript.json"), "w") as f:
        json.dump({"device": dev, "source": source, "duration": info.duration,
                   "language": info.language, "loops_removed_words": removed,
                   "segments": segments_out}, f, indent=2)
    with open(os.path.join(out_dir, "transcript.srt"), "w") as f:
        for i, s in enumerate(segments_out, 1):
            f.write(f"{i}\n{fmt_ts(s['start'])} --> {fmt_ts(s['end'])}\n{s['text']}\n\n")

    print(f"device={dev} duration={info.duration:.1f}s words={len(flat)} "
          f"(removed {removed} loop dupes) -> {out_dir}/transcript.*")
    print("--- TRANSCRIPT ---")
    print(text)


def main():
    ap = argparse.ArgumentParser(description="Transcribe a day's video (no .wav written).")
    ap.add_argument("day", nargs="?", type=int, help="Day number, e.g. 8")
    ap.add_argument("--source", help="Explicit source video path (overrides day mapping)")
    ap.add_argument("--out", help="Output dir (default: dayN/ under the repo)")
    a = ap.parse_args()
    if not a.source and a.day is None:
        ap.error("give a day number or --source")
    source = a.source or os.path.join(SOURCE_DIR, f"Day{a.day}of30.mp4")
    out = a.out or os.path.join(REPO, f"day{a.day}")
    if not os.path.exists(source):
        sys.exit(f"source not found: {source}\n(is the Storage1 disk mounted? see MEMORY.md)")
    transcribe(source, out)


if __name__ == "__main__":
    main()
