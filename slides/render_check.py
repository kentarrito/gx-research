"""Render every slide of a deck source folder to PNG and report the lowest content edge (layout / overflow check).

usage: <venv with playwright>/bin/python slides/render_check.py slides/<talk>/deck <out_dir>
       (LD_LIBRARY_PATH may need user-local libs on the EC2, see slides/README.md)

Reads deck/project/{deck.json,deck.css,slides/*.html} and deck/assets.json ({"<blob id>": "<path relative to deck/>"}),
so /_blob/<id> images resolve to the local files. Speaker notes are dropped. x-shape arrows are drawn as plain arrows.
A slide is flagged OVER when its content runs into the .src footnote or below y=1040.
"""
import json
import pathlib
import re
import sys

from playwright.sync_api import sync_playwright

D, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
deck = json.loads((D / "project/deck.json").read_text())
css = (D / "project/deck.css").read_text()
assets = {k: (D / v).resolve() for k, v in json.loads((D / "assets.json").read_text()).items()}
links = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck.get("faces", {}).values() if "href" in f)
ARROW = "clip-path:polygon(0 30%,60% 30%,60% 0,100% 50%,60% 100%,60% 70%,0 70%)"
PROBE = """() => {
  const sec = document.querySelector('section'); let mx = 0, who = '';
  for (const e of sec.querySelectorAll('*')) {
    if (e.closest('.src') || getComputedStyle(e).position === 'absolute') continue;
    const b = e.getBoundingClientRect(); if (b.bottom > mx) { mx = b.bottom; who = e.tagName + '.' + e.className; }
  }
  const s = sec.querySelector('.src'); return [Math.round(mx), who, s ? Math.round(s.getBoundingClientRect().top) : null];
}"""
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=0.5)
    for sid in deck["order"]:
        h = (D / f"project/slides/{sid}.html").read_text()
        h = re.sub(r"/_blob/([0-9a-f]+)", lambda m: "file://" + str(assets[m.group(1)]), h)
        h = re.sub(r"<aside>[\s\S]*?</aside>", "", h)
        html = (f"<html><head>{links}<style>body{{margin:0}} section{{width:1920px;height:1080px;box-sizing:border-box;"
                f"position:relative;overflow:hidden}} x-shape{{display:inline-block;flex:none;{ARROW}}} {css}</style></head>"
                f"<body>{h}</body></html>")
        f = OUT / f"{sid}.html"
        f.write_text(html)
        page.goto("file://" + str(f))
        page.wait_for_timeout(1500)
        bottom, who, src_top = page.evaluate(PROBE)
        over = (src_top is not None and bottom > src_top - 8) or bottom > 1040
        print(f"{sid:14s} bottom={bottom:5d} src_top={src_top} {who} {'OVER' if over else ''}")
        page.screenshot(path=str(OUT / f"{sid}.png"))
    browser.close()
