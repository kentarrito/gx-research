# 2026-12-12 lab meeting: GX x autonomous agents

- Deck (Claude Slides artifact, private to the owner until shared): https://claude.ai/artifact/PWycUGLr7CG2b3tpMB1rAG
- Data cut-off: experiments up to 2026-12-12 morning (59 agent-loop experiments, ~30 USD, ~23 GPU-h).
- 15 slides, in Japanese, with speaker notes:
  1. Background: cover, AI in mathematics (FunSearch to AlphaEvolve), the generate / verify / accumulate pattern applied to GX
  2. System: architecture, setup (5 USD/day cap, schedule, GPU limits), three safeguards (pre-registration, verifier, auditor)
  3. Problems: BC (parallel boundary conditions at low shear) and NT (negative triangularity vs shear)
  4. Results: CBC validation, operations overview, BC linear, BC nonlinear, NT linear, NT nonlinear (main result)
  5. Lessons from operation, discussion
- Presenter name on the cover is a placeholder (`[発表者名]`).
- Figures: `make_figures.py` -> `figures/`. Source numbers: `notes/agents/06_results_summary.md` and the experiment JSONs.
