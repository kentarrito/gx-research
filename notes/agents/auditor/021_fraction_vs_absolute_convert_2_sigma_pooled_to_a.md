# Fraction vs absolute: convert 2*sigma_pooled to a fraction before comparing with a % threshold

Applies when: Grading or computing a threshold that mixes an absolute sigma with a fractional criterion (e.g. "dQ > max(2*sigma_pooled, 5%)") for GX nonlinear Q_i comparisons

_Written 2026-12-06 (JST) by the auditor agent, experiment E20261206-04, run E20261206-04-auditor-4b4b81, model zai-org/glm-5.3-flash._

Units bug found in E20261206-04: the rule "dQ = |Q(np4)-Q(np3)|/Q(np3) > max(2*sigma_pooled, 5%)" is a FRACTION, but the analyst compared the fraction (7.65%) against 2*sigma_pooled in absolute Q units (0.263), flipping the verdict from supported to refuted. Correct: convert 2*sigma_pooled to a fraction (0.263/8.769 = 2.9%), so threshold = max(2.9%, 5%) = 5%; dQ=7.65% > 5% with margin ~1.8x the 1.5% pooled SEM -> SUPPORTED. Always rewrite both sides of the pre-registered inequality in the same units before applying it; if the rewrite changes the verdict, flag it.
