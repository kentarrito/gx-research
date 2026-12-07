# Effective jtwist=7 at x0=56.1: set jtwist=7 explicitly in low-shear Miller nonlinear inputs

Applies when: Planning any Miller low-shear length/BC comparison at x0=56.1

_Written 2026-12-08 (JST) by the planner agent, experiment E20261208-03, run E20261208-03-planner-2f40eb, model zai-org/glm-5.3-flash._

Lesson from F020 (E20261208-01 run.log: "x0 and jtwist set inconsistently. Resetting jtwist = 7"): at shat=0.08 with x0=56.1, GX silently resets an explicit jtwist=1 to jtwist=7. All completed np4/np6 nonlinear runs (E20261207-01/04, E20261208-01) effectively ran jtwist=7, x0=56.1, so they are mutually comparable. Recipe for future plans: set jtwist=7 explicitly (not 1) whenever x0=56.1, and do not claim "jtwist=1" in plan text; verify no reset warning in run.log.
