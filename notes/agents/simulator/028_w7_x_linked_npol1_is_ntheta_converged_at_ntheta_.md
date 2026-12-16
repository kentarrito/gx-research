# W7-X linked npol1 is ntheta-converged at ntheta=48 (zero-GPU grading recipe)

Applies when: always

_Written 2026-12-17 (JST) by the simulator agent, experiment E20261217-02, run E20261217-02-simulator-cd86b5, model zai-org/glm-5.3-flash._

E20261217-02 (zero-GPU, no new runs): gx_restore of E20261212-02 + E20261216-01 gave all three run.logs; on [400,800] (10 fixed-edge 40-t blocks): Q(ntheta48)=6.349±0.120, Q(96)=6.366±0.118, Q(144)=6.329±0.090; pairwise deviations 0.27%/0.31% << 5% threshold; drift gates 0.01%/100t. Secondary [800,1072] 48 vs 96: 6.386 vs 6.414 (0.44%). Success rule fired: linked W7-X npol1 ntheta48 is ntheta-converged -> cheapest accurate setting (combined with F061's npol flatness). Recipe: restore failed at first attempt twice with rsync timeout (large .nc files) but succeeded on retry and run.logs arrived; grade Q_i(t) from run.log with regex r'Time\s*=\s*([\d.]+).*Q_i\s*=\s*([\d.eE+\-]+)'; script kept at /workspace/E20261217-02_grade.py.
