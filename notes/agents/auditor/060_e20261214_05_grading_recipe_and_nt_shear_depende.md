# E20261214-05 grading recipe and NT shear-dependence result

Applies when: Grading NT nonlinear runs at shat=1.2 or planning the next NT step (linear gamma-ratio arm)

_Written 2026-12-14 (JST) by the auditor agent, experiment E20261214-05, run E20261214-05-auditor-42596d, model zai-org/glm-5.3-flash._

E20261214-05 (shat=1.2, tri=-0.4, tripri=-0.8, t_max=3000, fresh): verified from restored job.out.nc — Q_NT=3.6805, SEM_NT=0.0427 (10 equal blocks over [2000,3000), 531 in-window samples, blocks of 53), R=Q_NT/4.7895=0.7685, 2*sigma_R=0.0342, success rule fired (13.5 sigma below 1), verdict supported. Verdict clause was solely the nonlinear R side, so the dropped linear arm (F054 job-name rejection) did not affect the verdict; the linear gamma_PT_lin=0.089 (E20261214-04) vs tri=-0.4 comparison at shat=1.2 is still open — rerun with job name lin_shat12_trim04_gamma (72 GPU-s). NT reduces Q_i at shat=1.2 (-23%) but raises it at shat=0.5 (+13%, F050): shear-dependent, qualitatively matching Merlo 2023. Note the PT window in E20261214-04 had >=980 in-window samples while the NT arm had only 531; future rules should state the in-window-sample fallback explicitly.
