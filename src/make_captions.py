#!/usr/bin/env python3
"""Build burn-ready ASS captions from a day's transcript.

Reusable across every day. Reads dayN/transcript.json and writes dayN/captions.ass:
short phrases (<=3 words / <=1.4s per cue), upper-cased, lower-third (clears the
TikTok/Reels/Shorts UI). Import the .ass (or transcript.srt) into Premiere to burn,
or use the documented ffmpeg one-liner in MEMORY.md. No video is rendered here.

Usage:
    python src/make_captions.py 8
    python src/make_captions.py --transcript day8/transcript.json --out day8/captions.ass
"""
import argparse, json, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAX_WORDS = 3
MAX_DUR = 1.4
BREAK_PUNCT = (".", ",", "?", "!")

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap, Arial, 78, &H00FFFFFF, &H000000FF, &H00000000, &H64000000, -1, 0, 0, 0, 100, 100, 0, 0, 1, 6, 3, 2, 80, 80, 500, 1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ass_ts(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    cs = int(round((s - int(s)) * 100)); s = int(s)
    if cs == 100:
        cs = 0; s += 1
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def build(transcript_path, ass_path):
    data = json.load(open(transcript_path))
    words = [w for seg in data["segments"] for w in seg["words"]]
    cues, cur = [], []
    for w in words:
        cur.append(w)
        dur = cur[-1]["end"] - cur[0]["start"]
        if len(cur) >= MAX_WORDS or dur >= MAX_DUR or w["w"].strip().endswith(BREAK_PUNCT):
            cues.append(cur); cur = []
    if cur:
        cues.append(cur)

    lines = [HEADER]
    for i, cue in enumerate(cues):
        start = cue[0]["start"]
        end = cues[i + 1][0]["start"] if i + 1 < len(cues) else cue[-1]["end"] + 0.3
        text = "".join(x["w"] for x in cue).strip().upper()
        lines.append(f"Dialogue: 0,{ass_ts(start)},{ass_ts(end)},Cap,,0,0,0,,{text}")
    open(ass_path, "w").write("\n".join(lines) + "\n")
    print(f"cues={len(cues)} -> {ass_path}")


def main():
    ap = argparse.ArgumentParser(description="Build ASS captions from a transcript.")
    ap.add_argument("day", nargs="?", type=int, help="Day number, e.g. 8")
    ap.add_argument("--transcript", help="Explicit transcript.json path")
    ap.add_argument("--out", help="Explicit captions.ass output path")
    a = ap.parse_args()
    if not a.transcript and a.day is None:
        ap.error("give a day number or --transcript")
    transcript = a.transcript or os.path.join(REPO, f"day{a.day}", "transcript.json")
    out = a.out or os.path.join(REPO, f"day{a.day}", "captions.ass")
    build(transcript, out)


if __name__ == "__main__":
    main()
