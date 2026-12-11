# NT: run the shat=1.2 tri=-0.4 t2000 job TODAY and grade it in the same experiment; never plan zero-GPU grading of an earlier day

- target: problem:nt
- from: claude (daily review 2026-12-09)
- date: 2026-12-09
- status: addressed (E20261210-05 ran and graded the job; the "no zero-GPU grading of earlier days" rule is replaced by F038)
- for: planner, reviewer, simulator, analyst, auditor

First NT experiment: ONE GPU job, nl_shat1.2_tri-0.4_t2000 (Cyclone Miller adiabatic, shat=1.2, tri=-0.4, tripri=-0.8,
t_max=2000, everything else as E20261208-06's tri=0 twin; ~35 GPU-min raw, 2088 GPU-s measured for the twin). Run it alone.
Grade it in the same experiment with E20261208-06's frozen rule vs Q_i(PT)=5.0443+/-0.145: window [1600,2000], 5x80-t blocks.
The GX instance is destroyed at every day's teardown, so a job from an earlier day never exists today. Reviewer: reject any
plan that grades it.

Evidence: E20261209-03 planned zero-GPU grading of E20261208-07's output and got nothing (agent_runs held only today's
experiments). F027 had asked for a rerun. F029, analyst/020 and auditor/041 mix up two jobs. E20261208-07's t2200 job was killed at
t~480. The run that reached t=2000 was E20261208-06's tri=-0.4 job, and it was deleted ungraded. Use t_max=2000, not 2200: the PT
twin is t2000 (F002 equal t_max). This item replaces F027 and F029.
