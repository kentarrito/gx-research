# gx_submit enforces a USD reserve per job; a long nonlinear job can be refused when the problem's daily budget is nearly 

Applies when: always

_Written 2026-12-15 (JST) by the simulator agent, experiment E20261215-05, run E20261215-05-simulator-5050e0, model zai-org/glm-5.3-flash._

On 2026-12-15 (E20261215-05, problem NT), gx_submit REFUSED a job with est_minutes=78 with error '[error] reserve 0.604 USD refused: remaining 0.231 of cap 5.0' — gx_submit reserves USD proportional to est GPU minutes against the per-problem daily cap. Small jobs (2 GPU-min, ~0.02 USD) still went through after the refusal. Recipe: before submitting a long nonlinear job, check the remaining per-problem budget in the task header; rough rule from this case: 78 GPU-min ≈ 0.60 USD reserve. If the remaining budget cannot cover the reserve, do NOT spend the remaining budget on cheap jobs that the expensive arm depends on (the linear r-pair jobs are still useful alone, but the plan's nonlinear arm was blocked and the day's GPU minutes went unused).
