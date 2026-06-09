#!/usr/bin/env python3
"""Generate one printable, fillable PDF worksheet per day of the
TikTok 30-Day Challenge (June 2026).

Reads TIKTOK_JUNE_2026.md, extracts each day's plan, and renders a
PDF worksheet with the pre-planned details at the top and blank lines
below for your own voice, script, production notes, and post-mortem.

Output: tiktok/worksheets/day-XX.pdf (one per day, 30 total).
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path('/home/john/repos/youtube')
MD_FILE = ROOT / 'tiktok' / 'TIKTOK_JUNE_2026.md'
OUT_DIR = ROOT / 'tiktok' / 'worksheets'
HTML_DIR = OUT_DIR / 'html'

OUT_DIR.mkdir(parents=True, exist_ok=True)
HTML_DIR.mkdir(parents=True, exist_ok=True)

content = MD_FILE.read_text()

# Map each day id to its week
day_to_week = {}
week_titles = {
    1: 'Week 1 · Origin / Authority',
    2: 'Week 2 · Military Lane',
    3: 'Week 3 · College Lane',
    4: 'Week 4 · Business / Career Pivot',
    5: 'Week 5 · Synthesis / Wrap',
}
for week_num, day_ids in [
    (1, ['1', '2', '3', '4', '5', '6a', '6b']),
    (2, ['7', '8', '9', '10', '11', '12a', '12b']),
    (3, ['13', '14', '15', '16', '17', '18a', '18b']),
    (4, ['19', '20', '21', '22', '23', '24a', '24b']),
    (5, ['25', '26']),
]:
    for d in day_ids:
        day_to_week[d] = week_num

# Parse day blocks from the strategy file
day_pattern = re.compile(
    r'### Day (\d+[ab]?) — ([^—\n]+) — ([^\n]+)\n(.*?)(?=\n### Day|\n---\n|\Z)',
    re.DOTALL,
)
field_pattern = re.compile(r'^- \*\*([^:*]+):\*\*\s*(.+?)$', re.MULTILINE)

days = []
for m in day_pattern.finditer(content):
    day_id = m.group(1).strip()
    date = m.group(2).strip()
    title = m.group(3).strip()
    body = m.group(4).strip()

    fields = []
    for fm in field_pattern.finditer(body):
        key = fm.group(1).strip()
        val = fm.group(2).strip()
        # Strip leading/trailing emphasis around quoted text
        val = re.sub(r'^\*"(.*?)"\*$', r'"\1"', val)
        val = re.sub(r'^\*(.*?)\*$', r'\1', val)
        fields.append((key, val))

    days.append({
        'id': day_id,
        'date': date,
        'title': title,
        'fields': fields,
    })

print(f"Parsed {len(days)} day blocks")
assert len(days) == 30, f"Expected 30 days, got {len(days)}"

CSS = """
* { box-sizing: border-box; }
body {
  font-family: Georgia, 'Times New Roman', serif;
  max-width: 7.5in;
  margin: 0 auto;
  color: #222;
  line-height: 1.45;
  font-size: 11pt;
}
header {
  border-bottom: 2px solid #222;
  padding-bottom: 0.4em;
  margin-bottom: 0.8em;
}
header h1 {
  margin: 0;
  font-size: 22pt;
  letter-spacing: -0.5px;
}
header h2 {
  margin: 0.15em 0 0;
  font-size: 14pt;
  font-weight: normal;
  color: #444;
  font-style: italic;
}
header .theme {
  margin: 0.5em 0 0;
  font-size: 9pt;
  text-transform: uppercase;
  letter-spacing: 2px;
  color: #888;
}
h3 {
  font-size: 10pt;
  text-transform: uppercase;
  letter-spacing: 1.5px;
  border-bottom: 1px solid #bbb;
  padding-bottom: 0.2em;
  margin: 0.8em 0 0.4em;
  color: #555;
}
section { margin-bottom: 0.5em; }
section.planned {
  background: #f6f4ee;
  padding: 0.6em 0.9em;
  border-left: 3px solid #777;
  margin-bottom: 1em;
}
section.planned h3 { margin-top: 0; }
.field {
  margin-bottom: 0.35em;
  font-size: 10pt;
  line-height: 1.4;
}
.field-key { font-weight: bold; color: #333; }
.line {
  border-bottom: 1px solid #999;
  height: 1.5em;
  margin-bottom: 0.3em;
}
.metric-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 0.4em 1.2em;
  font-size: 10pt;
}
.metric-grid > div {
  border-bottom: 1px solid #999;
  padding-bottom: 0.15em;
}
.footer {
  margin-top: 1em;
  font-size: 8pt;
  color: #999;
  text-align: center;
  border-top: 1px solid #ddd;
  padding-top: 0.4em;
}
@page { size: letter; margin: 0.5in; }
"""


def html_escape(s):
    return (s.replace('&', '&amp;')
             .replace('<', '&lt;')
             .replace('>', '&gt;'))


def render_planned(fields):
    if not fields:
        return '<p><em>See strategy file.</em></p>'
    parts = []
    for k, v in fields:
        parts.append(
            f'<div class="field">'
            f'<span class="field-key">{html_escape(k)}:</span> '
            f'<span>{html_escape(v)}</span>'
            f'</div>'
        )
    return '\n'.join(parts)


def lines(n):
    return '\n'.join('<div class="line"></div>' for _ in range(n))


def generate_html(day, theme):
    title_safe = html_escape(day['title'])
    head = (
        '<!DOCTYPE html>\n<html>\n<head>\n'
        '<meta charset="utf-8">\n'
        f"<title>Day {day['id']} - {title_safe}</title>\n"
        '<style>\n' + CSS + '\n</style>\n'
        '</head>\n<body>\n'
    )
    body = f"""
<header>
<h1>Day {day['id']} &middot; {html_escape(day['date'])}</h1>
<h2>{title_safe}</h2>
<p class="theme">{html_escape(theme)}</p>
</header>

<section class="planned">
<h3>Pre-planned (from strategy)</h3>
{render_planned(day['fields'])}
</section>

<section>
<h3>Your voice &mdash; personal angle, story, the one line only you can say</h3>
{lines(7)}
</section>

<section>
<h3>Word-for-word script draft (target 15&ndash;60 seconds)</h3>
{lines(12)}
</section>

<section>
<h3>Production notes (location, props, B-roll, outfit)</h3>
{lines(4)}
</section>

<section>
<h3>After posting &mdash; what worked, what didn't, what to change</h3>
{lines(5)}
</section>

<section>
<h3>Metrics (24h after posting)</h3>
<div class="metric-grid">
<div>Views: ___________</div>
<div>Completion %: ____</div>
<div>Likes: ___________</div>
<div>Comments: ________</div>
<div>Shares: __________</div>
<div>Saves: ___________</div>
<div>Followers &plusmn;: ____</div>
<div>YT Shorts: _______</div>
<div>IG Reels: ________</div>
</div>
</section>

<p class="footer">TikTok 30-Day Challenge &middot; June 2026 &middot; Day {day['id']} of 30</p>
"""
    return head + body + '\n</body></html>'


# Generate HTML for each day
for day in days:
    week_num = day_to_week.get(day['id'], 0)
    theme = week_titles.get(week_num, '')
    html = generate_html(day, theme)
    html_path = HTML_DIR / f"day-{day['id']}.html"
    html_path.write_text(html)


# Convert each HTML to PDF via headless Chrome
generated = []
failed = []
for day in days:
    html_path = HTML_DIR / f"day-{day['id']}.html"
    pdf_path = OUT_DIR / f"day-{day['id']}.pdf"
    cmd = [
        'google-chrome',
        '--headless=new',
        '--no-sandbox',
        '--disable-gpu',
        '--no-pdf-header-footer',
        f'--print-to-pdf={pdf_path}',
        f'file://{html_path}',
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if pdf_path.exists() and pdf_path.stat().st_size > 1000:
        generated.append(pdf_path.name)
    else:
        failed.append((day['id'], result.stderr[:300]))

print(f"\nGenerated {len(generated)} PDFs")
if failed:
    print(f"FAILED: {len(failed)}")
    for d, err in failed[:3]:
        print(f"  Day {d}: {err}")
    sys.exit(1)
