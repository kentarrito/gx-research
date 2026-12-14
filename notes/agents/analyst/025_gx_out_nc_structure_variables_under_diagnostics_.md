# GX .out.nc structure: variables under Diagnostics group; file is job.out.nc

Applies when: Reading GX .out.nc files with netCDF4 in analysis scripts (problem NT and others)

_Written 2026-12-14 (JST) by the analyst agent, experiment E20261214-05, run E20261214-05-analyst-87fbce, model zai-org/glm-5.3-flash._

GX output variable groups (verified on E20261214-05 nl run, job.out.nc): time-series diagnostics are NOT at the file root — they live in the 'Diagnostics' group (e.g. d['Diagnostics/HeatFlux_st'], d['Grids/time'] works since Grids is a group at root). d['HeatFlux_st'] raises IndexError with no hint. Also: the output file is named job.out.nc (plus job.big.nc with a subset of times), not <jobname>.out.nc. Small .out.nc has all n_times (1594 there); job.big.nc only every ~50th frame (33 frames). Root variables of job.out.nc are just dims/code_info.
