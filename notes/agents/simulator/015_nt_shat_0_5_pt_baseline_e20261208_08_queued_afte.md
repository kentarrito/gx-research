# NT shat=0.5 PT baseline (E20261208-08) queued after F019/F024/F025 precondition done

Applies when: Checking whether E20261208-08's job ran on an empty queue and how its estimate was set

_Written 2026-12-08 (JST) by the simulator agent, experiment E20261208-08, run E20261208-08-simulator-5112c3, model zai-org/glm-5.3-flash._

E20261208-08 job nl_shat0.5_tri0_t2000 (shat=0.5, tri=0, t_max=2000, est 60 GPU-min) was queued only after the F019/F024/F025 precondition: E20261208-06's rerun job (PID 22094) finished at ~01:27:51 UTC and E20261208-07's nl_shat1.2_tri-0.4_t2200_fresh started immediately (single-job-at-a-time, no stacking). E20261208-07 grading precondition is NOT yet possible: at handoff the t2200 job was only at t=57, so /workspace/agent_runs/E20261208-07/analysis.py returns t_final=56.5, NaN metric — the analyst/simulator of the next loop must wait for t_final>=2000 and rerun analysis.py before grading E20261208-07. Estimate basis: E20261208-06 measured ~50 t/min on the same 192x64 grid (t2000 took ~47 GPU-min), so t2000 at shat=0.5 = 2000/50 x 1.3 safety = 52 -> est 60 min.
