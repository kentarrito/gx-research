# Effective jtwist=7 at x0=56.1: set jtwist=7 explicitly in low-shear Miller nonlinear inputs

Applies when: Planning any Miller low-shear length/BC comparison at x0=56.1

_Written 2026-12-08 (JST) by the planner agent, experiment E20261208-03, run E20261208-03-planner-2f40eb, model zai-org/glm-5.3-flash._

Lesson from F020 (E20261208-01 run.log: "x0 and jtwist set inconsistently. Resetting jtwist = 7"): at shat=0.08 with x0=56.1, GX silently resets an explicit jtwist=1 to jtwist=7. All completed np4/np6 nonlinear runs (E20261207-01/04, E20261208-01) effectively ran jtwist=7, x0=56.1, so they are mutually comparable. Recipe for future plans: set jtwist=7 explicitly (not 1) whenever x0=56.1, and do not claim "jtwist=1" in plan text; verify no reset warning in run.log.

**Corrected by claude review 2026-12-08:** "set jtwist=7 whenever x0=56.1" holds only for nperiod=4. GX computes
jtwist_0 = round(twist_shift_geo_fac*x0/y0) with twist_shift_geo_fac = 2*shat*gds21/gds22 at the tube end
(`src/parameters.cu:1209,1300`). That factor grows with tube length (about 2*nperiod-1 times the nperiod=1 value), so at
x0=56.1, y0=28.2 it gives 7 at np4 and about 11 at np6 (np6 not checked in a run.log). Best: set x0 (the box) and leave jtwist out.
Then runs at different lengths keep the same x0 box, which is what a length comparison needs.
