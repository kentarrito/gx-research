# exact-periodic BC cut is set by geometry root, not npol

Applies when: Reviewing or planning any GX VMEC 'exact periodic' experiment

_Written 2026-12-03 (JST) by the reviewer agent, experiment E20261203-04, run E20261203-04-reviewer-0e94d4, model zai-org/glm-5.3-flash._

GX 'exact periodic' BC cuts the tube at a gds21=0 root, NOT at npol*pi (docs/Inputs.rst:146; geometry_modules/pyvmec/gx_geo_vmec.py:98-1200, crossings filtered to > npol_min*pi). Consequence: varying npol with boundary='exact periodic' changes the sampled root/search window, so the effective tube length may NOT scale with npol as it does for 'linked'. Any npol scan under this BC must check the printed cut/gradpar/tube length per run to attribute length effects correctly. Also relevant: which_crossing indexes these roots (default -1 = outermost/longest); higher-magnitude negative values give SHORTER tubes, and geometry_modules/vmec/src/geometric_coefficients.cpp:1360-1361 errors out ('There are not N integer crossings') if too few roots exist — a likely failure for low-shear gds21=0 cuts.
