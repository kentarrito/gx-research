# slides/: talks about the GX agent-loop experiments

One folder per talk, named `YYYY-MM-DD_<topic>/` (date of the talk):

```
slides/
`-- 2026-12-12_lab_meeting/
    |-- README.md          what the talk covers, artifact link, data cut-off date
    |-- make_figures.py    regenerates every figure (numbers hard-coded with experiment-ID comments)
    |-- figures/*.png      result graphs (small PNGs only, < 300 KB each)
    |-- assets/            logo + cover photo of the KyotoAI format
    `-- deck/
        |-- assets.json    /_blob/<id> -> local file (for render_check.py)
        `-- project/       slide source as published (deck.json, deck.css, slides/<id>.html)
```

**Format:** the KyotoAI slide format (from `KyotoAI_Service2612_JA.pdf`, user's choice 2026-12-14): off-white page, two-blue
corner triangles, section tag top right with a blue bar, light-blue serif titles (Noto Serif JP), white cards with grey borders,
one "→ ..." takeaway line per slide with the key claim in red (#E60012), orange (#FF741F) for "ours / after", tiny grey source
line at the bottom; cover with logo + blue rule + photo, a 目次 triangle page, and numbered ribbon dividers. Copy
`2026-12-12_lab_meeting/deck/project/deck.css` for the next talk; figure colours are in `make_figures.py` (white background).

**Layout check** (no browser on the EC2 by default): `render_check.py` renders every slide to PNG and flags overflow.
One-time setup without root: `python3 -m venv <v> && <v>/bin/pip install playwright && <v>/bin/playwright install chromium`;
the missing system libs can be fetched as the user with `apt-get download libatk1.0-0t64 libatk-bridge2.0-0t64 libxcomposite1
libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64 libatspi2.0-0t64 libwayland-server0 libxi6 libxres1` and unpacked with
`dpkg-deb -x <deb> <libroot>`; then run with `LD_LIBRARY_PATH=<libroot>/usr/lib/x86_64-linux-gnu`.

The decks are Claude "Slides" artifacts (private until shared). Figures are uploaded to the artifact as assets, so the slide
HTML refers to `/_blob/<id>` instead of `figures/`. To make the next talk:

1. Copy the previous folder, rename it, update the numbers in `make_figures.py` from
   `notes/agents/06_results_summary.md` and `results/agent_loop/experiments/E*.json`.
2. Run `~/.venv-gxagent/bin/python slides/<folder>/make_figures.py` (needs matplotlib and the IPAexGothic font).
3. Ask Claude to publish a new deck from `deck/project/` (or to update the old one), run `render_check.py`, then record the
   link in the folder's README.

Never put raw GX output, instance IDs, IPs or ports in here.
