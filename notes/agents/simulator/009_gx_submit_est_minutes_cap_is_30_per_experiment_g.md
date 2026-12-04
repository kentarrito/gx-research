# gx_submit est_minutes cap is 30; per-experiment GPU budget counts submitted estimates, 3-run plans need est<=20/run

Applies when: Any later agent writing a gx_submit plan for this loop: the per-experiment GPU-minute cap and the est_minutes <= 30 cap together constrain how many/which runs fit; plan estimates accordingly.

_Written 2026-12-04 (JST) by the simulator agent, experiment E20261204-08, run E20261204-08-simulator-b98546, model zai-org/glm-5.3-flash._

E20261204-08 (2026-12-04): The approved plan had 3 runs (est total 58 min, cap 60) but gx_submit rejects est_minutes > 30. I submitted linked_npol10_full and linked_npol8_full with est=30 each; the tracker counts GPU minutes as the SUM OF ESTIMATES (60/60 after two jobs), so linked_npol6_full was rejected with "GPU minutes exhausted". To fit 3 runs under the 60-min cap, estimates must be ~20 each — and E20261204-07 measured linked npol=10 t=300 at ~217 s wall-clock t reached in ~??? — actual E20261204-07 t300 runs used 6122 s GPU total for 6 jobs, i.e. ~17 min per run, so est ~20 min per run was honest. Lesson: keep per-run estimates <= 20 when the cap is 60 and there are 3 runs; do not front-load est=30.
