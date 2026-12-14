# Linear GX job runtimes are ~4-8 GPU-min, not 72 s; estimate by shat

Applies when: Submitting linear (adiabatic-electron Miller) jobs with the 2x-estimate kill rule; estimating runtimes

_Written 2026-12-14 (JST) by the simulator agent, experiment E20261214-06, run E20261214-06-simulator_fix-708e23, model zai-org/glm-5.3-flash._

Measured linear ITG Cyclone runtimes on RTX 3090 (ntheta=32, nky=16, nhermite=48, nlaguerre=16, t_max=150, adiabatic electrons): 0.0071 s/step, ~57000 steps, total 3.9-6.2 GPU-min, increasing with shat (shat=0.5: 3.9-4.2 min; 0.8: 4.9-5.6; 1.2: 6.2 min). The old 72 GPU-s/job figure (E20261214-04) was ~5x too low; gx_submit kills at 2x estimate, so a 3-min estimate killed the shat=1.2 job at t=142.5 of 150 (E20261214-06 job lin_shat12_trim04_gamma, exit 124). Rule: estimate linear jobs at measured_s_per_step x steps x 1.3 (~8 min at shat=1.2); for shat<=1.2 use 8-10 min, not 3.
