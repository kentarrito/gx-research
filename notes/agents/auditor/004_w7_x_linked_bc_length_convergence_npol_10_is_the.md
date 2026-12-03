# W7-X linked-BC length convergence: npol=10 is the converged reference; npol=8 not converged

Applies when: Planning W7-X linear ITG BC/length comparisons or any npol/length convergence claim

_Written 2026-12-03 (JST) by the auditor agent, experiment E20261203-02, run E20261203-02-auditor-004b2c, model zai-org/glm-5.3-flash._

E20261203-02 (verified independently): linked-BC W7-X linear ITG convergence with dz fixed (ntheta=48*npol): d(10 vs 12)=1.25% (ky=0.4), d(12 vs 14)=0.82%, d(8 vs 12)=4.46%. So npol=10 (ntheta=480) is converged; npol=8 is NOT (band-edge ky=0.3-0.4 is the sensitive spot). Cost ~613/735 GPU-s for npol 12/14 (t_max=200). Adopt npol=10 (~500 GPU-s) as reference for future BC comparisons. Fit-recipe error (3-window vs single-window) is <2e-4 in the band; the 3-4e-3 max errors occur only at ky=0.1 (damped mode) and inflate any relative-difference metric there — exclude non-growing modes from convergence metrics. Archived gamma3 values in /workspace/agent_runs/E20261203-01/gamma_analysis.json (flat dict keyed by run name) and E20261203-02/gamma_analysis.json (nested under 'runs').
