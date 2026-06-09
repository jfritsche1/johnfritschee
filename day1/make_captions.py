import json

SRC = "/home/john/repos/youtube/day1/transcript.json"
ASS = "/home/john/repos/youtube/day1/captions.ass"

MAX_WORDS = 3
MAX_DUR = 1.4
BREAK_PUNCT = (".", ",", "?", "!")

def ass_ts(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    cs = int(round((s - int(s)) * 100))
    s = int(s)
    if cs == 100:
        cs = 0; s += 1
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"

def main():
    data = json.load(open(SRC))
    words = [w for seg in data["segments"] for w in seg["words"]]

    cues = []
    cur = []
    for w in words:
        cur.append(w)
        txt = "".join(x["w"] for x in cur)
        dur = cur[-1]["end"] - cur[0]["start"]
        ends_punct = w["w"].strip().endswith(BREAK_PUNCT)
        if len(cur) >= MAX_WORDS or dur >= MAX_DUR or ends_punct:
            cues.append(cur); cur = []
    if cur:
        cues.append(cur)

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap, Arial, 78, &H00FFFFFF, &H000000FF, &H00000000, &H64000000, -1, 0, 0, 0, 100, 100, 0, 0, 1, 6, 3, 2, 80, 80, 760, 1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for i, cue in enumerate(cues):
        start = cue[0]["start"]
        # extend each cue to the next cue's start so captions don't flicker/gap
        end = cues[i + 1][0]["start"] if i + 1 < len(cues) else cue[-1]["end"] + 0.3
        text = "".join(x["w"] for x in cue).strip().upper()
        lines.append(f"Dialogue: 0,{ass_ts(start)},{ass_ts(end)},Cap,,0,0,0,,{text}")

    open(ASS, "w").write("\n".join(lines) + "\n")
    print(f"cues={len(cues)} -> {ASS}")

if __name__ == "__main__":
    main()
