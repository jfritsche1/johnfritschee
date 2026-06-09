# MEMORY — read this first

This is John's **30-video short-form challenge** (June 2026): one short/day for TikTok, YouTube
Shorts, and Instagram Reels. This file is the portable brain for the project — everything you need to
pick up the work on a freshly-cloned repo. Personal/strategy context lives in the docs referenced
below; this file is the *operating procedure*.

## The non-negotiable rules (do not violate, do not re-litigate)

1. **No defense-employer names in public content — EVER.** Never name John's defense employers (current
   or past) — **Hawkeye 360, Innovative Signal Analysis (ISA), Raytheon, Northrop Grumman, or any
   future defense employer** — anywhere a viewer could see or hear it: bios, scripts, video
   descriptions, on-screen text, thumbnails, captions, **and burned-in B-roll / screen recordings**.
   Internal planning docs (this file, `CREATOR_BIO.md`, `ideas/`) MAY reference them. In public copy,
   John is "an engineer" / "a software engineer"; anchor credibility to the Marine Corps service +
   UCLA/UCI degrees, never an employer.
   - ⚠️ **Screen-recording days leak this.** Day 8 had the Chrome **bookmarks bar** visible with a
     folder named "ISA". Always scrub extracted frames of the **browser chrome** (bookmarks bar, tab
     titles, window titles, taskbar) on any screen-share video. Best fix is upstream: record in a
     **clean/guest Chrome profile with the bookmarks bar hidden (Ctrl+Shift+B)**. If footage already
     has it, mask that row (see "OPSEC masking" below).

2. **Posting cadence: Mon–Sat, two on Saturday (AM + PM), Sundays OFF for Sabbath.** Non-negotiable —
   never propose daily or Sunday posting.
   - **"Day N" = the Nth video, NOT the Nth calendar day.** With 7 videos/week, the Saturday-PM slots
     are videos 7, 14, 21, 28.
   - **The Saturday-PM video is ALWAYS the Sabbath sign-off** — the locked weekly ritual and brand
     moat: same desk / Psalm 91 on the wall / light / angle each week. Opener "It's Saturday. I'm
     signing off for the Sabbath," closer "Whatever you're carrying, set it down for a day. See you
     Monday." Hashtags lean Sabbath/rest/family, not the weekday topic.

## Key docs

- `PLAN.md` — the running topic list (Day N → topic).
- `tiktok/TIKTOK_JUNE_2026.md` — the master calendar: per-day hook, on-screen text, core message,
  persona, CTA, and status. Reconcile against `PLAN.md`. **Update the status cell when you build a
  day** (convention: `🎬 cut, ready — dayN/`).
- `BIO.md`, `CREATOR_BIO.md`, `PANEL.md`, `IDEAL_AUDIENCE.md` — voice, personas, audience, strategy.

## Repo layout

```
src/                 reusable pipeline (transcribe + captions) — see below
dayN/                per-video deliverables (TEXT ONLY):
  transcript.txt/.json/.srt   from src/transcribe.py
  captions.ass                from src/make_captions.py (burn-ready)
  PUBLISHING_PACKAGE.md        the deliverable (see conventions below)
*.mp4 *.wav .venv    gitignored — never committed (see .gitignore)
```

Source footage lives **outside the repo** on the external disk: `/media/john/Storage1/johnfritschee/DayNof30.mp4`
(1080×1920 portrait). If it's not mounted: `udisksctl mount -b /dev/sda4` (no sudo needed).

## Pipeline (src/) — environment

Machine has an RTX 4060. The venv is built with **`uv`** (system `python3 -m venv` is broken — no
`python3.12-venv`, no passwordless sudo). To recreate on a fresh clone:

```bash
uv venv                                  # /home/john/.local/bin/uv
uv pip install faster-whisper nvidia-cublas-cu12 nvidia-cudnn-cu12
```

**GPU gotcha:** CTranslate2 needs the bundled NVIDIA libs on `LD_LIBRARY_PATH` or it errors
`libcublas.so.12 not found`. The nvidia namespace packages have no `__file__`, so locate the libs via
`find <site-packages>/nvidia -name lib -type d`. **`src/run.sh` does this for you** — prefer it.

## Pipeline — usage

```bash
./src/run.sh 8                 # transcribe Day8of30.mp4 (from Storage1) + build captions
./src/run.sh 8 --no-caps       # transcribe only
python src/transcribe.py 8     # transcribe only (assumes LD_LIBRARY_PATH already set)
python src/make_captions.py 8  # captions only (from day8/transcript.json)
```

- **No `.wav` is ever written** — `transcribe.py` reads audio straight from the source `.mp4`.
- **No video is rendered by the pipeline.** It produces only text artifacts + `captions.ass`.
- `transcribe.py` auto-strips **faster-whisper repetition hallucinations** (`dedupe_loops`): the model
  sometimes loops a phrase and collapses the copies onto one timestamp (a run of zero-duration words).
  Those runs are detected and removed; the count shows as `loops_removed_words` in `transcript.json`.
  Always sanity-read the transcript for leftover repeats anyway.

## Final video = John's job, in Premiere

John renders/edits the final video himself (Adobe **Premiere Pro** + **Audition**). **Do not produce
`.mp4`/`.wav` files** as part of a publishing package. Hand him `captions.ass` (or `transcript.srt`)
to import, plus the copy. Captions are styled lower-third (clears the platform UI), ≤3 words/cue.

**OPSEC masking (when footage already leaks something):** the proven approach is an ffmpeg `drawbox`
over just the offending row, color-matched to the background, time-gated to when it's visible — e.g.
Day 8 used `drawbox=x=0:y=708:w=1080:h=52:color=0x282828:t=fill:enable='gte(t,13.5)'`. If you ever
render such a fix, **write the output to Storage1, not the repo**, and verify frame-by-frame that the
leak never appears. Tell John so he can bake the same mask into his Premiere cut.

## Publishing-package conventions (`dayN/PUBLISHING_PACKAGE.md`)

- **Build from the ACTUAL transcript**, never an imagined script. Open with a short summary of what he
  actually said, the duration, and the format (talking-head vs screen-share).
- Pull the hook / on-screen text / CTA from that day's block in `tiktok/TIKTOK_JUNE_2026.md`. If the
  next-day tease isn't spoken, recover it from the calendar's CTA.
- Provide copy for **all three platforms**: TikTok (caption + hashtags inline + pinned comment),
  Instagram Reels (caption; hashtags in **first comment** per IG convention; pinned comment),
  YouTube Shorts (≤100-char searchable title + description + pinned comment).
- **Finance days:** keep the on-camera disclaimer — echo *"Not financial advice — financial
  education"* in every caption/description. Tickers are examples, not recommendations.
- A **Notes** section at the end: flag any OPSEC fixes, transcript cleanups, caption-placement
  choices, and compliance with the no-employer rule. Keep Day 1 pinned during the challenge.
- Match the voice/structure of prior days' packages (`day1/`…`day7/` are good references).
