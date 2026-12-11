"""Static configuration of the GX agent loop (one place to change caps, prices, models, GPU policy).

Design: notes/agent_structure.md. Every value here is read at import; override a few from the environment for tests
(AGENTLOOP_STATE, AGENTLOOP_CAP_USD, AGENTLOOP_FAKE=1).
"""
from __future__ import annotations

import csv
import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, Tuple

REPO = Path(__file__).resolve().parent.parent                       # ~/gx-research
SEIMEI_DIR = Path(os.path.expanduser("~/SEIMEI_plasma"))                  # reference only: .env.ec2, notify.sh, reranker bootstrap
ENV_FILE = SEIMEI_DIR / ".env.ec2"
STATE = Path(os.environ.get("AGENTLOOP_STATE", REPO / ".agentloop"))  # untracked: ledger, seimei runs, work dirs
NOTES_DIR = Path(os.environ.get("AGENTLOOP_NOTES", REPO / "notes" / "agents"))
RESULTS_DIR = Path(os.environ.get("AGENTLOOP_RESULTS", REPO / "results" / "agent_loop"))  # tracked, small json only
VASTAI = Path(os.path.expanduser("~/.venv-vast/bin/vastai"))        # CLI keyed via ~/.config/vastai (key never in argv)
SSH_KEY = Path(os.path.expanduser("~/.ssh/id_ed25519"))
NOTIFY = SEIMEI_DIR / "scripts" / "notify.sh"
FAKE = os.environ.get("AGENTLOOP_FAKE") == "1"                     # fake Vast/GX backends for offline tests

JST = timezone(timedelta(hours=9))

ROLES = ("planner", "reviewer", "simulator", "analyst", "auditor")


def jst_date(ts: datetime | None = None) -> str:
    return (ts or datetime.now(timezone.utc)).astimezone(JST).strftime("%Y-%m-%d")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------- money
DAILY_CAP_USD = float(os.environ.get("AGENTLOOP_CAP_USD", "5.0"))   # per JST date: LLM + reranker + web search + GX GPU
SAFETY_MARGIN_USD = 0.25          # kept free for teardown + the last agent's overshoot
RERANKER_USD_PER_MTOK = 0.04      # user rule 2026-12-02: reranker billed by tokens, not by the pod's GPU time;
                                  # 0.10 until 2026-12-11 (user: 2/5 of that; at 0.10 it took 3.3-3.8 USD on days the pod was up)
RERANKER_CHARS_PER_TOKEN = 3.5    # token estimate for reranker inputs (no tokenizer on the EC2); conservative
WEB_SEARCH_USD = 0.005            # Google CSE price per query beyond the free tier (counted for every query)

MODEL = "zai-org/glm-5.3-flash"   # all roles for now (user 2026-12-02); change per role in ROLE_CFG
EFFORT = "low"


def _llm_prices() -> Dict[str, Tuple[float, float]]:
    out: Dict[str, Tuple[float, float]] = {}
    p = SEIMEI_DIR / "seimei" / "llm_models.csv"
    try:
        with open(p, encoding="utf-8") as f:
            for row in csv.DictReader(line for line in f if not line.startswith("#")):
                out[row["id"]] = (float(row["input_per_1m"]), float(row["output_per_1m"]))
    except Exception:
        pass
    out.setdefault("zai-org/glm-5.3-flash", (0.15, 0.5))
    return out


LLM_PRICES = _llm_prices()        # model -> (USD per 1M input, USD per 1M output)


def llm_usd(model: str, in_tok: int, out_tok: int) -> float:
    pin, pout = LLM_PRICES.get(model, (1.0, 4.0))
    return in_tok * pin / 1e6 + out_tok * pout / 1e6


@dataclass
class RoleCfg:
    max_steps: int
    max_usd: float                # hard token budget of one run (also capped by what is left of the day)
    model: str = MODEL
    effort: str = EFFORT


ROLE_CFG: Dict[str, RoleCfg] = {
    "planner": RoleCfg(max_steps=30, max_usd=0.15),     # 24 until 2026-12-05 (planner now also searches)
    "reviewer": RoleCfg(max_steps=24, max_usd=0.15),
    "simulator": RoleCfg(max_steps=40, max_usd=0.25),
    "analyst": RoleCfg(max_steps=30, max_usd=0.20),
    "auditor": RoleCfg(max_steps=20, max_usd=0.12),
}

# ---------------------------------------------------------------- GPU policy
GPU_NAMES = ["RTX_3090", "RTX_4090", "RTX_A5000", "RTX_A6000"]
CUDA_ARCH = {"RTX 3090": 86, "RTX A5000": 86, "RTX A6000": 86, "RTX 4090": 89}
MAX_GX_INSTANCES = 1              # "too many GPUs": more than this many gx-agent GX instances -> extras destroyed
MAX_GPUS_PER_INSTANCE = 1
MAX_DPH = 0.60                    # USD/h ceiling for a GX instance (incl. storage)
GX_IMAGE = "nvidia/cuda:12.4.1-devel-ubuntu22.04"
GX_DISK_GB = 60
LABEL_PREFIX = "kentarrito-gx-agent"  # every instance this system creates; the watchdog only touches this prefix.
                                    # Starts with USER_NAME: the Vast account is shared with teammates (rule 2026-12-06)
RERANKER_LABEL = f"{LABEL_PREFIX}-reranker"
RERANKER_IMAGE = "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404"
RERANKER_MAX_DPH = 0.60
RERANKER_DISK_GB = 80

LOOP_GPU_MIN = 120                # GPU minutes an approved plan may request per loop (sum of job estimates); 60 until 2026-12-05
JOB_MAX_MIN = 90                  # one job's estimate may not exceed this; 30 until 2026-12-05 (user: raised for nonlinear runs)
JOB_KILL_FACTOR = 2.0             # a job is killed at this x its estimate
POLL_S = 60                       # orchestrator poll of the job queue (code, not an agent)
VERIFY_GIVEUP_MIN = 30            # verifier unreachable (ssh drop) this long while jobs run -> infra error, grade what is known
HARVEST_MAX_MB = 300              # job files larger than this are not copied to the EC2 (restart files never are)
HEARTBEAT_STALE_MIN = 25          # watchdog destroys gx-agent instances when the orchestrator heartbeat is older

# ---------------------------------------------------------------- notes
NOTE_TAU = 5.0                    # base Qwen3-Reranker-4B. 2026-12-02: tau 3.0 gave a note at every eligible point (steps 2 and 5, always);
                                  # 5.0 = 0.85 quantile of the best logit over the 27 logged decision points (exp33's rule). Recalibrate as data grows.
NOTE_MIN_STEP = 2
NOTE_COOLDOWN = 2
NOTE_MAX_PER_RUN = 2
NOTE_WRITE_MAX_PER_RUN = 3
NOTE_MAX_CHARS = 4000

# ---------------------------------------------------------------- feedback (user 2026-12-05)
FEEDBACK_DIR = NOTES_DIR / "feedback"   # notes/agents/feedback/NNN_<slug>.md: feedback from the user, Claude or loop agents
FEEDBACK_WRITE_MAX_PER_RUN = 1
FEEDBACK_CTX_MAX = 10             # open/standing entries injected into every agent's context: all from user/claude first,
FEEDBACK_CTX_AGENT_MAX = 5        # then at most this many of the newest agent-written ones (agents write eagerly, 12-05 test)


@dataclass
class Paths:
    date: str = field(default_factory=jst_date)

    @property
    def day(self) -> Path:
        p = STATE / self.date
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def ledger(self) -> Path:
        return self.day / "ledger.jsonl"

    @property
    def runs(self) -> Path:
        p = self.day / "seimei_runs"
        p.mkdir(parents=True, exist_ok=True)
        return p

    def work(self, exp_id: str) -> Path:
        p = self.day / "work" / exp_id
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def results(self) -> Path:
        p = RESULTS_DIR / self.date
        p.mkdir(parents=True, exist_ok=True)
        return p


HEARTBEAT = STATE / "heartbeat"
GX_SRC = Path(os.environ.get("AGENTLOOP_GX_SRC", REPO / ".agentloop" / "gx_src"))   # read-only GX clone for agents
INSTANCES_FILE = STATE / "instances.json"       # untracked: ids / ip / ports of the live instances
OUTPUTS = STATE / "outputs"                     # untracked: job folders copied off the GX instance (<exp_id>/<job>/), see gx.harvest
