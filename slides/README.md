# slides/: talks about the GX agent-loop experiments

One folder per talk, named `YYYY-MM-DD_<topic>/` (date of the talk):

```
slides/
`-- 2026-12-12_lab_meeting/
    |-- README.md          what the talk covers, artifact link, data cut-off date
    |-- make_figures.py    regenerates every figure (numbers hard-coded with experiment-ID comments)
    |-- figures/*.png      result graphs (small PNGs only, < 300 KB each)
    `-- deck/project/      slide source as published (deck.json, deck.css, slides/<id>.html)
```

The decks are Claude "Slides" artifacts (private until shared). Figures are uploaded to the artifact as assets, so the slide
HTML refers to `/_blob/<id>` instead of `figures/`. To make the next talk:

1. Copy the previous folder, rename it, update the numbers in `make_figures.py` from
   `notes/agents/06_results_summary.md` and `results/agent_loop/experiments/E*.json`.
2. Run `~/.venv-gxagent/bin/python slides/<folder>/make_figures.py` (needs matplotlib and the IPAexGothic font).
3. Ask Claude to publish a new deck from `deck/project/` (or to update the old one), then record the link in the folder's README.

Never put raw GX output, instance IDs, IPs or ports in here.
