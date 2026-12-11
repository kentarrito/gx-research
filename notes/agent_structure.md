# Agent structure for autonomous GX research (design note, 2026-12-02)

Status: **implemented 2026-12-02 in `agentloop/`** (see §8 for what was built and how it differs from the proposal). This note reviews the user's plan (planner -> simulator -> result checker, knowledge
notes + rmtrain from SEIMEI exp33, daily cost cap), says what the recent "AI scientist" literature suggests, and proposes a
structure and a build order. Facts about our own GX runs come from `agents/02_experiment_log.md`; facts about exp33 come from
`SEIMEI_plasma/exp27_kentarrito_rmtrain_exps/exp33_staged_rm/{METHOD1,RESULTS1}.md`.

## 1. The user's plan (as proposed)

```
planning agent -> simulation agent -> result check agent (web paper search, feasibility, novelty)
knowledge notes + rmtrain in the simulation agent (reward from errors) and in the planning agent (reward from the checker)
cost checker: tokens of seimei agents (default glm-flash) + Vast GPU cost; daily limit; agents run until the limit
```

## 2. What the literature says (short, with the lesson for us)

| System / paper | Structure | Lesson for a GX agent |
|---|---|---|
| The AI Scientist v1/v2 (Sakana; arXiv 2504.08066) | idea -> novelty check (Semantic Scholar) -> experiment manager running a **tree search** over experiment variants -> write-up -> LLM reviewer | experiments are a tree (fix, refine, ablate), not a line; novelty is checked **before** spending compute |
| Google AI co-scientist (2025) | generate -> reflect -> rank in an Elo **tournament** of hypotheses -> evolve; a meta-review agent feeds critiques back | pairwise comparison of ideas is more reliable than absolute LLM scores |
| DeepScientist (arXiv 2509.26603, ICLR 2026) | discovery as **Bayesian optimisation**: LLM surrogate scores ~5,000 ideas, UCB picks ~1,100 to validate, a cumulative **Findings Memory** | <0.5 % of ideas succeeded; **validation is the bottleneck**, so cheap filtering before the expensive run is where the gain is |
| Kosmos (Edison, arXiv 2511.02824) | a structured **world model** shared by a data-analysis agent and a literature agent, ~200 rollouts per run; every claim linked to code or a source | a persistent, structured state (not a chat log) is what keeps a long campaign coherent; traceability of every number |
| Foam-Agent / MetaOpenFOAM (CFD; arXiv 2505.04997, 2407.21320) | architect -> input writer -> runner -> **error-diagnosis/reviewer loop**, RAG over the solver docs and tutorial cases | closest analogue to our simulation agent: success = the case runs and is physical; most of the work is input-file consistency and error recovery |
| Plasma GraphRAG (arXiv 2604.06279, Garbet et al.) | knowledge graph from plasma papers -> LLM recommends gyrokinetic parameter ranges | a structured literature store for *parameter choice* is a known, published piece we can reuse as a planner tool |
| Luo, Kasirzadeh, Shah, "Hidden pitfalls of AI scientist systems" (arXiv 2509.08713, NeurIPS 2025) | audit of AI Scientist v2 and Agent Laboratory | failures: wrong benchmark choice, leakage, metric misuse, **positive-result bias**; the internal reward saw test results. An auditor that reads **logs and code** catches far more than one reading the final write-up |

I found no published LLM agent that runs gyrokinetic codes end to end (search 2026-12-02); ITER advertises a 2026 postdoc on
"agentic AI for the exploitation of fusion simulations". So an autonomous GX agent itself is still fairly open ground.

## 3. Assessment of the plan

### 3.1 planner -> simulator -> checker
Right skeleton (it is the AI Scientist / Agent Laboratory shape). Four changes I would make:

1. **Check novelty and feasibility before the GPU runs, not after.** A post-hoc novelty check throws away the GPU time of every
   non-novel idea. Split the checker in two: an **idea reviewer** (literature, novelty, feasibility, cost estimate) that gates the
   plan, and a **result auditor** that checks the finished experiment. `research_ideas/` (2026-12-02) was exactly a manual idea
   review: 4 of 10 ideas were mostly answered or needed another code, which an after-the-fact check would have found only after paying for runs.
2. **Pre-register the success rule.** The plan must fix, before any run, the metric, the threshold, the held-out cases and the
   error bars (as in `research_ideas/README.md`, "What LLM can grade means"). The auditor grades against that rule only. This is
   the main defence against positive-result bias and post-hoc metric shopping (Luo et al.).
3. **Put deterministic checks between the LLMs.** GX lies in ways an LLM will not notice: it exits 0 without output when
   `python` is missing, and `omega_kxkyt` reports growth for stable cases (`agents/03_gx_gotchas.md`). A **verifier script**
   (not an LLM) runs after every job: output file exists, no NaN, linear phase is exponential, nonlinear Q is saturated
   (block-averaged trend test), resolution doubled on a sample of runs, CBC regression still reproduces 0.143 / 7.6.
   LLMs then reason over verified numbers, never over raw logs alone.
4. **Make it a loop with memory, not a line.** The checker's verdict and every result go into a **findings store** the planner
   reads next time (DeepScientist's Findings Memory, Kosmos' world model). Without it, the planner re-proposes dead ends.

### 3.2 Knowledge notes + rmtrain in the simulation agent (reward from errors)
Good fit, with care:
- **Notes fit this domain well.** Most failures in a new solver are procedural (input keys, Hermite/Laguerre resolution,
  boundary options, geometry module, which diagnostic to trust). That is the kind of note exp26/exp33 delivered. Seed the pool
  from `agents/03_gx_gotchas.md`, the GX docs and the benchmark inputs.
- **"Fewer errors" is a hackable reward.** The cheapest way to have no error is to run a trivial or under-resolved case.
  Reward should be **task success on a fixed task suite with known answers** (e.g. "CBC linear, kinetic electrons: gamma(ky)
  within 5 % of the reference"; "set up a low-shear case with the twist-shift BC"), with errors, retries and wasted GPU-minutes
  as a secondary penalty. exp11 (GKV) already had this design: physics features removed, benchmark as grader.
- **Counterfactual replays are expensive here.** exp33's reward label needs ~30 continuations per point (5 notes x 5 + 5 control)
  and still had split-half reliability only **0.17-0.36**. In exp33 a continuation cost ~0.01-0.025 USD of tokens; with GX in the
  loop each continuation may also launch a GPU job (minutes on a 3090). Mitigations: (a) **cache GX results by input-file hash**
  (same input -> same output; replays that write the same input pay nothing); (b) replay only cheap stages (input writing,
  linear runs, short `t_max`); (c) score input files with a dry-run validator before any GPU time.
- **Start from the base reranker.** In exp33 the base Qwen3-Reranker-4B with notes helped (+0.038 / pooled +0.023 vs no note)
  while the trained r0 / r1 did not beat base. Train only once the GX note pool, the task suite and enough logged runs exist.

### 3.3 rmtrain in the planning agent (reward from the result checker)
This is the weakest part of the plan:
- **Too few episodes.** One plan -> result cycle takes hours to days of GPU; a day gives a handful of planning episodes, not the
  hundreds of labelled points per round exp33 used.
- **The reward is an LLM judge, and exp33 showed what that does.** r0 was trained on the judge's label, learned the judge's taste
  (notes early), and was **worse than base** on the real score (-0.036 ± 0.017). A planner trained on an LLM novelty/feasibility
  judge will learn to write plans that sound novel to that judge.
- **Novelty judgment by LLMs is unreliable**, and the checker has no ground truth for it.

Suggestion: for the planner, use the checker's output as **notes and memory** (lessons, closest prior work, failed directions),
not as a training reward. If a learned signal is wanted later, use **verifiable** outcomes: did the experiment answer its
pre-registered question (yes/no/inconclusive), cost vs estimate, and the result auditor's hard checks; plus rare human ratings.
Pairwise ranking of plans (co-scientist tournament) is a better use of an LLM judge than absolute scores.

### 3.4 Cost checker with a daily limit
Necessary; I would change "run until the limit is exceeded" in three ways:
1. **Reserve before spending, do not detect after.** Each GPU job gets a cost estimate (runtime model from our measured
   s/step x steps x $/h) and is only launched if `spent + reserved + estimate <= daily cap`. Kill a job at 1.5-2x its estimate.
   Token calls the same way, per agent role.
2. **Bill instance-hours, not job-hours.** The real leak is an idle Vast instance (it bills while up; stopped instances still bill
   storage). The ledger should read `vastai show instances` (`dph_total`, uptime), and the orchestrator should own the
   instance lifecycle (stop or destroy when the queue is empty) as a **standing policy the user approves once** (AGENTS.md
   requires the user's OK to destroy; ask for that policy explicitly).
3. **Stop on lack of progress, not only on money.** e.g. 3 consecutive failed jobs, 2 plans rejected in a row, or no new verified
   finding in N USD -> pause and push a notification. Burning the whole daily budget in a retry loop is the likely failure.

Rough scale (for choosing the cap): one RTX 3090 always on ≈ $4.8/day (at the $0.20/h we paid); it runs ~100 adiabatic-electron
nonlinear CBC runs/day (7-15 min each) or about one kinetic-electron run per 1-2 days (~10-20 A100-h ≈ 20-40 h on a 3090).
GLM-flash agent runs cost ~0.01-0.025 USD each in exp33, so 200 runs/day ≈ $2-5. **With one GPU the binding limit is GPU
throughput, not dollars**; the dollar cap matters once several GPUs or a strong planner/checker model are used. Also track
**cost per verified finding**, the number that says whether the system is worth running.

## 4. Proposed structure

```
                         +--------------------------------------------------+
                         |  Orchestrator (plain Python state machine, no LLM)|
                         |  job queue, budget ledger, instance lifecycle,    |
                         |  stop rules, notifications (ntfy)                 |
                         +---------+--------------------------+-------------+
                                   |                          |
     Findings store / experiment registry (YAML/JSON per experiment, in git; the "world model")
                                   |                          |
  (1) Planner  ->  (2) Idea reviewer  ->  (3) Simulation agent  ->  (4) Verifier  ->  (5) Analyst  ->  (6) Result auditor
   proposes K       literature search,      input writer + runner       scripts:         numbers,        reads plan + logs +
   plans with a     closest prior work,     (submit, never wait),       output exists,    plots, fits     code + numbers;
   pre-registered   novelty, feasibility,   fixes errors, notes         saturation,       vs the pre-     grades vs the pre-
   rule + cost      cost; pairwise rank;    from the GX pool            convergence,      registered      registered rule;
   estimate         gate (and human gate                                CBC regression    metric          writes findings +
                    above X USD)                                                                          lessons -> store
```

Roles and models:

| # | Role | What it does | Model | Volume |
|---|---|---|---|---|
| 0 | Orchestrator | events, queue, ledger, lifecycle, stop rules | **code** | - |
| 1 | Planner | reads the findings store and research goal, proposes K plans: hypothesis, runs (fidelity ladder: linear -> low-res NL -> converged NL), pre-registered rule, cost | strong model, low volume | few/day |
| 2 | Idea reviewer | arXiv / Semantic Scholar / OpenAlex search, **fetches and quotes** the closest papers (no citation without a fetched abstract), feasibility in GX, cost check; ranks plans pairwise; passes the best | strong or mid model | few/day |
| 3 | Simulation agent (seimei code_act) | writes GX inputs from templates, dry-run validates, submits jobs, diagnoses failures; knowledge notes from the GX pool | **glm-flash** | many/day |
| 4 | Verifier | deterministic checks per job (see 3.1.3) | **code** | every job |
| 5 | Analyst | turns verified outputs into the pre-registered numbers + plots (scripts first, LLM to write new analysis code when needed) | glm-flash | per experiment |
| 6 | Result auditor | grades against the pre-registered rule, checks logs/code (Luo et al.), writes a finding (or "inconclusive"/"failed: why") and lessons | strong model | per experiment |

Asynchrony: GX jobs run minutes to days. Agents never wait or poll (AGENTS.md); the orchestrator wakes the next agent when the job
ends (job exit hook or a single scheduled check), the same pattern as `notify.sh`.

Experiment registry entry (one file per experiment, the training data later):
```yaml
id: E0007
goal: "low-shear BC: cheapest accurate parallel BC"        # links to research_ideas/03
hypothesis: ...
preregistered: {metric: "rel. error of Q_i vs reference", threshold: 0.1, heldout: [...], error_bar: "block average"}
runs: [{input_hash: ..., gx_commit: 3865a537, gpu: RTX3090, est_usd: 0.05, actual_usd: ..., verifier: pass, outputs: ...}]
cost: {tokens_usd: ..., gpu_usd: ...}
verdict: {status: supported|refuted|inconclusive|failed, auditor_notes: ..., human_check: null}
lessons: [...]                                              # becomes knowledge notes for agents 1 and 3
```

## 5. Where notes + rmtrain go (revised)

| Agent | Notes | Learned reranker | Label |
|---|---|---|---|
| Simulation | yes, from day one (GX gotchas, input recipes, error fixes; base reranker) | later, after ≥ a few hundred logged task runs | task-suite success (known answers) minus error/GPU-waste penalty; replays with the GX result cache |
| Planner | yes: findings store + lessons + closest prior work as notes | not before there are ≥ ~100 completed plan->verdict pairs | verifiable verdict (answered the pre-registered question?), cost vs estimate; LLM judge only pairwise and never alone (exp33 r0 lesson) |
| Idea reviewer / auditor | notes on known pitfalls (Luo et al. checklist, our GX gotchas) | no | - |

## 6. Build order (each step useful on its own)

1. **Ledger + orchestrator + verifier.** Cost ledger (tokens per role from seimei usage, Vast `dph_total` x uptime), budget
   reservation, stop rules, ntfy; verifier scripts; CBC linear + nonlinear regression as the smoke test. No LLM needed.
2. **GX task suite + simulation agent with notes (base reranker).** 10-20 tasks with known answers (from GX benchmarks and our
   runs); measure success / cost with and without notes, the way exp33 measured notes.
3. **Planner + idea reviewer + auditor on one well-posed research question**: idea 03 (low-shear BCs) or 10 (budgeted
   multi-fidelity search), both auto-gradable (`research_ideas/README.md`). A human reads every verdict for the first weeks.
4. **rmtrain for the simulation agent** with the result cache and cheap-stage replays.
5. Planner learning only if steps 1-4 produce enough verified plan->verdict pairs.

## 7. Open decisions for the user

- Daily cap value and split (GPU / tokens); whether the orchestrator may stop/destroy Vast instances on its own (standing OK).
- Which model for planner / reviewer / auditor (glm-flash for all is cheapest but the judgment roles are where quality matters).
- Where seimei runs: on the GPU instance (code_act local) or on the EC2 driving GX over SSH (README "Next steps").
- Human gates: approve every plan above X USD? read every "supported" verdict before it counts as a finding?

## 8. Implementation (2026-12-02, `agentloop/`)

User decisions (2026-12-02): daily cap **5 USD per JST date** (LLM + reranker + web search + GX GPU); **GLM-5.3 Flash
(low effort) for every role**; base Qwen3-Reranker-4B for notes on a **separate Vast pod whose cost is counted per token
(0.1 USD / 1M)**, not by its GPU time; agents may get GPUs, the system enforces the GPU limit and destroys every
instance at the end of the day; seimei runs on the EC2; no human gate on verdicts.

| Piece | File | What it does |
|---|---|---|
| Orchestrator (code, no LLM) | `agentloop/orchestrator.py` | day -> loops; planner (2 plans) -> reviewer gate (one re-plan) -> plan frozen -> GX instance -> simulator -> code waits for the GPU queue -> verifier -> one fix round -> analyst -> auditor; git push per loop; `finally`: destroy all instances, day summary, phone push |
| Cost ledger | `agentloop/ledger.py` | append-only per JST day (`.agentloop/<date>/ledger.jsonl`, untracked); spent = closed entries + live GX dph x uptime; `reserve()` before every GPU job (worst case = 2x estimate) and before creating the instance (25 min); 0.25 USD safety margin |
| Vast | `agentloop/vast.py` | CLI keyed via `~/.config/vastai` (key never in argv); only `kentarrito-gx-agent-*` labels (`config.LABEL_PREFIX`; was `gx-agent-*` before 2026-12-06); GX instance: cheapest 1-GPU 3090/4090/A5000/A6000 <= 0.60 USD/h, GX pinned to the local clone's commit; reranker pod: `SEIMEI_plasma/scripts/vast_remote.sh reranker` (ships seimei/, scripts/ only, no keys) |
| GPU policy | orchestrator `gpu_policy()` + `agentloop/watchdog.py` (cron, 10 min) | > 1 GX instance or > 1 GPU -> extras destroyed; heartbeat older than 25 min or cap reached -> all `gx-agent-*` destroyed + push |
| GX jobs | `agentloop/gx.py`, `agentloop/remote/run_job.sh` | `gx_submit` writes the input, starts the job detached; jobs queue on a GPU `flock`; killed at 2x the estimate |
| Verifier (change 3) | `agentloop/remote/verify_gx.py` | per job: out.nc exists, finite, log errors, linear gamma(ky) from Phi2_kyt (never omega_kxkyt), nonlinear Q block average + saturation test; plus a daily Cyclone linear **build check** (gamma_max 0.143 at ky 0.40 +- 3 %) |
| Pre-registration (change 2) | `tools.validate_plan`, `SubmitVerdictTool` | a plan needs metric / success_rule / fail_rule / error_bar; it is frozen on approval; the auditor cannot return supported/refuted when no job passed the verifier |
| Review before GPU (change 1) | `SubmitReviewTool` | needs >= 1 literature query; every cited URL must have appeared in that run's search results (OpenAlex `literature_search`, Google CSE `web_search`); pairwise choice between the 2 plans |
| Memory (change 4) | `agentloop/registry.py`, `agentloop/notes.py` | registry `results/agent_loop/experiments/<id>.json` (planner reads the digest); agents write notes only in `notes/agents/<role>/NNN_<slug>.md` (max 3 per run, 4 kB each); hand-written `notes/agents/0*.md` are read-only for agents |
| Knowledge notes | `agents.CountingNoteSession` | pool = all notes (hand-written split per item + agent notes, rebuilt before every agent run), base reranker, tau 3.0 (hand-set near exp33's 3.18; calibrate from the logged decisions), after a tool output from step 2, cooldown 2, <= 2 per run, no draft review |
| Agent tracking | `agentloop/agents.py`, `agentloop/report.py` | one json line per agent run in `results/agent_loop/<date>/agent_runs.jsonl`: role, model, effort, start/end UTC, duration, steps, tool calls, tool errors, input/output tokens, LLM / reranker / web USD, notes inserted (id, score, step) and written, jobs submitted, stop reason, token-limit hit, final text; `python -m agentloop.report` |
| Tools | `agentloop/tools.py` | `read_repo` (read-only), `read_gx`/`grep_gx` (local GX clone, same commit), `list_notes`, `write_note`, `read_registry`, `literature_search`, `web_search`, `gx_exec` (shell on the GX instance, 120 s), `gx_submit`, `gx_jobs`, `submit_plan`/`submit_review`/`save_result`/`submit_verdict`. **No code runs on the EC2** (seimei's `python`/`edit` are not offered): the EC2 holds `.env.ec2` and is shared |

Run: `bash scripts/run_agent_day.sh 2` (detached, phone push at the end; log `.agentloop/<date>/day.log`). Offline test:
`AGENTLOOP_FAKE=1 AGENTLOOP_NOTES=<copy> AGENTLOOP_RESULTS=<tmp> python -m agentloop.orchestrator --loops 1 --no-reranker --no-git`
(fake GPU, real LLM; its token cost still lands in today's ledger).

Known limits / caveats:
- Token USD is computed from `seimei/llm_models.csv` prices (GLM-5.3 Flash 0.15 / 0.5 per 1M, cached input counted at full price):
  an estimate, not the aiand invoice. Reranker tokens are estimated as chars / 3.5 and booked at `RERANKER_USD_PER_MTOK`
  (0.10 USD/M until 2026-12-11; 0.04 since, user decision, because at 0.10 the reranker took 3.3-3.8 of the 5 USD on days it was up).
- Job output survives the daily teardown (2026-12-11): `gx.harvest` rsyncs job folders (no restart files, <= 300 MB per file)
  to the untracked `.agentloop/outputs/<exp_id>/<job>/` when jobs finish, before grading and at teardown (partial output of
  running jobs included; the record gets `unfinished_at_teardown`). Agents copy them back with the `gx_restore` tool (F038).
  A verifier ssh error is "unknown", not "no job pending": `wait_jobs` keeps waiting up to `VERIFY_GIVEUP_MIN` (30), and the
  verifier is re-run with retries before the analyst (if unreadable) and before the auditor. Experiments cut off by the day
  end are marked `status: unfinished`. The watchdog path (orchestrator dead) still destroys without harvesting.
- GPU USD = Vast `dph_total` x uptime from creation (includes boot + build, ~10-20 min/day). The reranker pod's GPU time is
  logged as `gpu_uncounted` (not in the cap, by the user's rule) but it does bill.
- arXiv's API returns 403 from this EC2 (2026-12-02), hence OpenAlex.
- A day that runs past JST midnight keeps its start date in the ledger; the watchdog then reads the new (empty) day.
- Offline test 2026-12-02 (fake GPU, 1 loop): planner 16 s / reviewer 64 s / simulator 18 s / analyst 12 s / auditor 9 s,
  0.074 USD total; the reviewer found and cited St-Onge, Barnes & Parra 2022 (phase-shift periodic BC for low shear); the
  auditor correctly refused "supported" because the fake instance's `gx_exec` was a no-op.

### 8.1 First real day (2026-12-02, after two infrastructure failures)

Day 2 of the loop (87 min, 2 loops, 1.15 USD counted against the cap; real money about 1.7 USD because the reranker pod's GPU
time, 0.51 USD, is not counted by rule and bills while the pod is up). Details of the physics in `agents/02_experiment_log.md` (E4/E5).
- **What worked**: planner -> reviewer (real citations, pairwise choice) -> simulator -> verifier -> analyst -> auditor ran end to end on GX; the
  second loop built on the first (its plan cited E20261202-03 and added the smoke-run gate from its lessons); the verifier caught 4 failed smoke jobs; the
  auditor reproduced numbers from `.out.nc` and downgraded fragile claims (fit-window dependence of the exact-periodic delta). I recomputed the headline numbers from
  the stored verifier output: they agree to within the fit-window difference.
- **Notes helped inside a loop**: the simulator's fix round (loop 1) got its own earlier VMEC note at score 6.9 and finished in 58 s
  (first attempt 701 s, 3 failed jobs); loop 2's simulator needed no fix round (118 s, 0 tool errors). Confounded (the plan also changed), n = 2: not a measurement.
- **Notes were not selective at tau 3.0**: every agent got a note at steps 2 and 5 (best logits 1.7-6.9, median 3.7); tau is now 5.0
  (0.85 quantile of the 27 logged points). Several served notes were irrelevant to the role (the NCCL gotcha to the reviewer).
- **What the GLM-5.3-Flash agents missed**: the E04 length scan changed `ntheta`-per-length together with `npol` (gotcha 13) and the linear `nkx=1`
  runs cannot test twist-and-shift linking (gotcha 14); planner, reviewer, analyst and auditor all accepted it, and the analyst and auditor then
  wrote notes asserting "npol=6 is not length-converged" (corrected in place). A domain-confounder check was added to the reviewer prompt; the real fix is a stronger
  reviewer model or a human glance at the plan, which is the knob "scale up the model gradually" turns.
- **Weak pre-registered rule accepted**: E03 passed with "at least one of three VMEC BCs within 10 %" (a rule that is nearly always true). The reviewer should
  reject success rules that cannot fail.
- **Infrastructure lessons**: provisioning must be tested before agents spend tokens (now: GX is built at day start with a 40 s smoke start, bad hosts are blacklisted,
  failure stops the day); a Vast host can stay "not ready" for 15 min (one retry fixed it); the reranker pod takes 10-33 min to boot.
  **2026-12-05 (JST) day: 0 experiments.** Both GX instances (64137289, 64139038, RTX 3090, cheapest offers) and the 2nd reranker pod hit
  "not ready after 900s"; the 1st reranker pod booted but its smoke curl got an empty body (`JSONDecodeError`) because
  `vast_remote.sh` falls through its vLLM/rmsearch wait loops silently. Cost 0.21 USD of GPU. The code logged no reason for "not ready",
  so the cause is unproven; fixes (2026-12-05): ssh/scp no longer pin host keys in `~/.ssh/known_hosts` (Vast reuses IP:port pairs;
  with `accept-new` a reused pair with a new key fails every ssh = indistinguishable from "not ready"), ready timeout 900 -> 1500 s,
  a not-ready machine is blacklisted so the retry rents a different one (before, the retry could land on the same machine), the timeout
  error now carries Vast status/status_msg, last ssh stderr and the container log tail; the reranker gets 10 more min of smoke retries
  from the EC2 side and its error carries the vLLM/rmsearch log tails. Probe: `scripts/probe_gx_provision.py` (provision + build +
  smoke + destroy, no agents).
  **2026-12-06 (JST) day: 0 experiments again** (review: `agents/claude_review/2026-12-06.md`). Attempt 1: GX and reranker were
  rented on the **same machine 138174**, which could not reach Docker Hub (`Error response from daemon: Get
  "https://registry-1.docker.io/v2/": ... connection refused`, then `retries exceeded`); both waited the full 1500 s. Attempt 2: GX
  ready in 54 s, built, then the smoke start returned empty stdout (`RC=?`, cause not knowable: ssh drop or the `&&` chain
  short-circuiting, no rc/stderr kept); with only 2 GX attempts the day stopped, noticed only when the 45-min reranker wait ended
  (21:45 UTC) although the 2nd reranker pod was healthy and booting. 0.18 USD GPU booked + ~0.045 USD of the 2nd reranker booked nowhere.
  Fixes (2026-12-06, mock-tested only, the next real day is the test): `wait_ready` aborts after 240 s of registry/network
  errors without pull progress and blacklists the machine; GX and reranker never share a machine (`vast.IN_USE`, rent under a
  lock); smoke start without the `&&` chain, prints `NO_INPUT` (not blacklisted) if the input is missing, retries once when no
  RC line comes back and keeps ssh rc + stderr in the error; build time and smoke RC are logged; GX gets up to 4 hosts within 100
  min (each failure logged at once); the day stops waiting for the reranker as soon as GX has failed for good; pods still booting at
  teardown are booked from their creation time; `vast.CANCEL` stops provisioning threads at teardown (12-06 exit hung 39 min).
- **Cost per agent role** (both days, `python -m agentloop.report`): LLM 0.46 USD for 11 agent runs (~0.04 USD each); simulator and analyst dominate (300-750k input tokens per run).

### 8.2 Daily schedule and phone pushes (2026-12-03)

- **Cron** (EC2 user crontab, tag `# gx-agentloop-daily`): `0 21 * * *` UTC = **06:00 JST** every day (user 2026-12-03; first set
  to 18:00 JST, moved the same day; first cron firing 2026-12-04 06:00 JST, the 12-03 day was started by hand at 12:45 JST) ->
  `scripts/cron_agent_day.sh 8` (install/remove: `--install [loops]` / `--uninstall`). The day runs loops until **8 loops or the
  5 USD counted cap**, whichever comes first (MIN_LOOP_USD 0.6 stops it earlier). At ~0.4-0.6 USD counted and ~30-45 min per loop
  (12-02 numbers) a full day is ~4-6 h, i.e. it ends around noon JST.
  Real money is higher than the counted cap: the reranker pod's GPU time (~0.3 USD/h on 12-02) is not counted by the user's rule.
- The wrapper takes `flock .agentloop/day.lock` (a day still running at the next 06:00 -> push "day NOT started", skipped),
  `git pull --ff-only`, then runs the orchestrator in the foreground (cron detaches it; by hand: `nohup bash scripts/cron_agent_day.sh 8 &`); log `.agentloop/<date>/day.log`, cron's own
  output `.agentloop/cron.log`. It pushes only if the day cannot start or the orchestrator dies (non-zero exit).
- **Pushes from the orchestrator** (`notify()` -> `SEIMEI_plasma/scripts/notify.sh send`, priority high for failures):
  `day started` (max loops, budget left); after **every loop** a title `loop k/N: <outcome>` from `loop_outcome()`, body = plan title,
  GX jobs ok/total + GPU min, Cyclone build check pass/fail, the auditor's verdict summary (280 chars), loop min/USD and day USD;
  `day done` with a tally of outcomes. Outcome labels:

| Label | Meaning |
|---|---|
| SUCCESS | verdict `supported` against the pre-registered rule |
| RESULT | verdict `refuted`: a meaningful negative answer |
| NO CLEAR RESULT | GX ran but the question was not answered (`inconclusive`), or the auditor gave no verdict |
| NO RUN | reviewer rejected every plan, or the simulator queued no GX job |
| FAILED | GPU provisioning failed, all GX jobs failed, auditor verdict `failed`, or the loop crashed |
| STOPPED (budget) | the cap was hit inside the loop |

- Auditor robustness: in the 12-03 offline test the auditor wrote "inconclusive" as prose and never called `submit_verdict`
  (2 steps); `_grade()` now re-runs it once with its final text and an explicit instruction. The retry path compiled but was not
  exercised (the second test's auditor submitted directly).
- Tests 2026-12-03: two fake-GPU 1-loop runs (real GLM, 0.15 USD on the 12-03 ledger): start / loop / day-done pushes sent with 0
  failures; the classifier labels the four 12-02 experiments NO RUN, NO RUN, SUCCESS, NO CLEAR RESULT (E01/E02 were the apt-failure
  loops; under today's code they would end as FAILED (GPU provisioning)). Not tested: a real cron firing (first one 2026-12-04 06:00 JST).

### 8.3 Two problems per day, feedback, planner search, GX code edits (2026-12-05)

User decisions 2026-12-05 (`kentarrito.md`, Dec 5): problem BC moves to **nonlinear** runs; from the 2026-12-05 06:00 JST
run the day spends **4 loops on BC, then 4 loops on research idea 01** (negative triangularity, "NT"); each problem gets
**at most half the cap (2.5 USD)**; GPU limits raised to **90 GPU-min per job, 120 per experiment**; the planner gets web
search; agents may edit GX code; a failed reranker pod is destroyed and retried once; a feedback store for runs/outcomes.

| Piece | File | What it does |
|---|---|---|
| Problems | `agentloop/problems.py` | `PROBLEMS` (key, idea file, loops, USD, goal text) and `SCHEDULE = ["bc", "nt"]`; registry entries carry `problem`; the planner's digest is filtered to its problem; `--problems nt` runs a subset |
| Budget split | `agentloop/ledger.py` `set_scope` | inside a problem, `remaining()` = min(day cap left, problem share left); a problem stops when < 0.6 USD of its share is left, the next problem still runs; `day_summary.json` has `problems: {bc: {loops, usd, stop}, ...}`; pushes are tagged `[BC]` / `[NT]` |
| Goals | `problems.py` `BC_GOAL`, `NT_GOAL` | BC: nonlinear adiabatic-electron Q_i (cost/saturation first, BC at matched length, Q vs tube length, exact periodic); NT: adiabatic electrons, pre-registered delta rule, linear delta x shat pre-scan, then nonlinear Q |
| Feedback | `notes/agents/feedback/` (format in its README), `notes.py` `feedback_digest`/`write_feedback`, tools `read_feedback`/`write_feedback` (all roles, 1 write per run) | open/standing items are injected into every agent's context, filtered by role (`for`) and problem (`target`: `problem:x`, or an experiment id resolved through the registry); user/Claude items first, then the newest 5 agent items; planner lists `addresses_feedback`. Pointer note `notes/agents/05_feedback.md` (in the knowledge pool) and `~/AGENTS.md` |
| Planner search | `tools.ROLE_TOOLS["planner"]` | `literature_search` (OpenAlex) + `web_search` (Google CSE, 0.005 USD/query, DuckDuckGo fallback); planner max_steps 24 -> 30 |
| GX code edits | `tools.GxPatchTool`/`GxBuildTool`, `gx.py` `patch`/`build_variant`, `remote/patch_gx.py`, `remote/run_job.sh` (3rd arg = binary) | only when the approved plan has `code_change`; exact-text replacement in a per-experiment copy `/workspace/gx_var/<exp>/` on the GPU instance (stock `/workspace/gx` untouched; path escapes refused); incremental `make` with `PWD` set and `geometry.cu` recompiled (GX_PATH is baked in at compile time from `$PWD`); then a `patched_cbc_check` Cyclone job on the patched binary; `gx_submit(build="patched")`; diff + build status in the registry (`gx_patch`); auditor checks diff and check job. seimei's own `edit` stays off: it would write on the shared EC2 that holds the keys |
| Reranker | `orchestrator._provision_reranker` | failed boot -> pod destroyed at once, machine blacklisted, one fresh pod tried; second failure -> push "notes reranker unavailable", day runs without notes (12-04: the stuck pod billed 0.81 USD all day) |

Tests 2026-12-05 (nothing on a real GPU):
- Live tool test: `web_search` (Google CSE, results), `literature_search` (OpenAlex), `write_note` all work. Past use: the
  reviewer called `web_search` 5 times on 12-02..04, 4 with Google results, 1 query with quoted phrases returned nothing on
  both backends. Before today the planner had no search tool and no role had `edit` (by design, §8).
- `patch_gx.py` on a mock GX tree: exact edit applied to the copy only, stock unchanged, `../` refused, ambiguous old_text
  refused, GX_PATH resolved to the copy. **Not yet run on a real Vast instance with the real GX Makefile**: the first plan with
  a `code_change` is the real test (watch its `patched_cbc_check`).
- Tools against FakeGX: patch refused without `code_change`, patched submit refused before a build, build queues the check
  job, 95-min estimate refused, feedback limit 1 per run.
- Day control flow with stub loops: cheap loops -> 4 BC + 4 NT; 0.8 USD loops -> BC stops on its share after 3, NT still
  runs 3; budget exception inside a BC loop -> BC ends, NT runs 4.
- One real-GLM loop per problem on the fake GPU (isolated state, 0.21 USD of LLM): BC planner planned a nonlinear pilot
  (s/step, saturation, linked vs periodic at ŝ=0.08) citing F001; NT planner planned a linear delta x shat pre-scan with a
  fixed delta rule; both used `literature_search` (not `web_search`); reviewers cited real NT/BC papers. Found: the NT plan
  listed a 15-point scan as ONE run, so the simulator hit the GPU-minute cap after 3 of 17 jobs (PLAN_SPEC now says one entry
  per GX job); three agents wrote feedback on the same issue (hence the user/Claude-first ordering and the 5-item agent cap).

Caveat: with 120 GPU-min loops a full day can run well past noon JST (worst case ~16 h of jobs); the reranker pod bills
(uncounted) for the whole day, ~0.15-0.3 USD/h.

## Sources
- AI Scientist v2: https://arxiv.org/abs/2504.08066 ; https://github.com/sakanaai/ai-scientist-v2
- DeepScientist: https://arxiv.org/abs/2509.26603
- Kosmos: https://arxiv.org/abs/2511.02824
- Hidden pitfalls of AI scientist systems: https://arxiv.org/abs/2509.08713
- Foam-Agent: https://arxiv.org/abs/2505.04997 ; MetaOpenFOAM: https://arxiv.org/abs/2407.21320
- Plasma GraphRAG: https://arxiv.org/abs/2604.06279
- ITER 2026 postdoc topics (agentic AI for fusion simulations): https://www.iter.org/sites/default/files/media/2025-12/research-topics-for-postdoctoral-researcher_iter_2026.pdf
- Google AI co-scientist (Gottweis et al. 2025, arXiv 2502.18864): from memory, not re-checked in this session.
