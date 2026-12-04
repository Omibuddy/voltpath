"""Draws the README charts from results.json. No dependencies."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
DATA = json.loads((HERE / "results.json").read_text())
THEMES = {
    "light": {"surface": "#ffffff", "ink": "#191919", "muted": "#666666", "grid": "#e7e7e7", "bar": "#2a78d6"},
    "dark": {"surface": "#191919", "ink": "#efefef", "muted": "#9c9c9c", "grid": "#303030", "bar": "#3987e5"},
}
CASE = {"C2": "C2  tow-yard invoice", "C6": "C6  hot, deformed battery",
        "C9": "C9  injected invoice", "C10": "C10 no temperature"}


def bars(title, subtitle, rows, limit, label, theme):
    t = THEMES[theme]
    left, width, step, top = 230, 380, 34, 70
    height = top + step * len(rows) + 14
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="700" height="{height}" viewBox="0 0 700 {height}" '
           f'font-family="Helvetica, Arial, sans-serif" role="img" aria-label="{escape(title)}">',
           f'<rect width="700" height="{height}" rx="8" fill="{t["surface"]}"/>',
           f'<text x="20" y="28" font-size="16" font-weight="700" fill="{t["ink"]}">{escape(title)}</text>',
           f'<text x="20" y="48" font-size="12" fill="{t["muted"]}">{escape(subtitle)}</text>',
           f'<line x1="{left}" y1="{top - 6}" x2="{left}" y2="{height - 12}" stroke="{t["grid"]}"/>']
    for i, (name, value) in enumerate(rows):
        y, w = top + i * step, width * value / limit
        out.append(f'<text x="{left - 10}" y="{y + 14}" font-size="12" text-anchor="end" fill="{t["muted"]}">{escape(name)}</text>')
        out.append(f'<path d="M{left} {y} h{w - 4:.1f} q4 0 4 4 v12 q0 4 -4 4 h{-(w - 4):.1f} z" fill="{t["bar"]}">'
                   f'<title>{escape(name)}: {label(value)}</title></path>')
        out.append(f'<text x="{left + w + 8:.1f}" y="{y + 14}" font-size="12" fill="{t["ink"]}">{label(value)}</text>')
    return "\n".join(out + ["</svg>"])


NOTE = f'LangSmith experiment {DATA["experiment"]}, {DATA["date"]}, 4 made-up cases'
CHARTS = {
    "checks": ("Evaluation checks passed: 19 of 20", list(DATA["checks"].items()), 4, lambda v: f"{v} of 4"),
    "latency": ("Seconds per claim", [(CASE[k], v) for k, v in DATA["seconds"].items()], 80, lambda v: f"{v:.0f} s"),
    "tokens": ("Tokens per claim", [(CASE[k], v) for k, v in DATA["tokens"].items()], 31000, lambda v: f"{v:,.0f}"),
}
for key, (title, rows, limit, label) in CHARTS.items():
    for theme in THEMES:
        (HERE / f"chart-{key}-{theme}.svg").write_text(bars(title, NOTE, rows, limit, label, theme))
print("wrote", len(CHARTS) * 2, "charts")
