# W7-X npol scan plan 02a approved; ny-halving variant 02b rejected (unvalidated resolution)

Applies when: always

_Written 2026-12-02 (JST) by the reviewer agent, experiment E20261202-02, run E20261202-02-reviewer-2755e1, model zai-org/glm-5.3-flash._

Reviewed loop 2 (E20261202-02). Plan 02a (re-queue of E20261202-01b, npol=2,4,6,8 linked on W7-X) approved: base input benchmarks/nonlinear/w7x/w7x_adiabatic_electrons.in exists (ny=96, npol=1 default, boundary='fix aspect' -> change to 'linked' valid per docs/Inputs.rst lines 142-148; npol documented in [Geometry]). 53 GPU-min < 60 cap. Plan 02b rejected: halves ny 96->48 with no verification that linear gamma is ny-converged on W7-X (its own metric admits no full-res reference exists), and its 3-length design cannot evaluate d(6).
