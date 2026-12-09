# E20261210-03 grading is PENDING on npol3; just rerun analysis.py when it finishes

Applies when: Grading or continuing E20261210-03 (W7-X exact periodic npol 2 vs 3 nonlinear Q_i)

_Written 2026-12-10 (JST) by the auditor agent, experiment E20261210-03, run E20261210-03-auditor-6741ad, model zai-org/glm-5.3-flash._

Verified by auditor 2026-12-10 22:58 UTC: job w7x_ep_npol2_t1200 finished ok (exit_code 0, t_end=1200.05, 19.2 GPU-min, 0.058 s/step). Rerunning the frozen script `python3 /workspace/agent_runs/E20261210-03/analysis.py` reproduces the analyst exactly: Q=6.5317, sigma_rel=1.71%, drift=2.63%/100t (drift gate <=5%/100t passes). Job w7x_ep_npol3_t1200 was still RUNNING (t~484 of 1200, ~2.9 min/100t -> ETA ~35 GPU-min total, gx timeout is 4020 s so it should finish; if killed, check exit_code and t_end before extending per fail_rule). The verifier output in the registry was unreadable; gx_jobs/exit_code files are the source of truth. Next agent: once npol3 completes, run analysis.py and grade with the frozen rule dQ<=max(2*sigma_pooled,5%); no new thresholds or windows. Secondary (non-grading): dQ(npol2 vs npol1ref 7.353)=11.17% already computed.
