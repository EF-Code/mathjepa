# ProofJEPA pilot receipt

Lean 4.34.0 verified all 1,800 generated training transitions. The test
contains 24 frozen problems on five nonzero leaves, with every shortest
path at least three rewrites. The 30,188-parameter neural models had
identical architecture, transition data, update count and paired seeds.
This is synthetic size extrapolation within addition, not generalization
across theorem families. The failed-`sorryAx` canary and the independent
certificate reruns were both enforced.

| Arm | Solved at 8 checks | Solved at 32 checks | Solved at 96 checks |
| --- | ---: | ---: | ---: |
| Fixed breadth-first | 0 | 0 | 1 |
| JEPA, seeds 17 / 29 / 43 | 1 / 0 / 2 | 3 / 3 / 5 | 6 / 5 / 8 |
| Contrastive, same seeds | 1 / 1 / 2 | 5 / 8 / 9 | 9 / 13 / 19 |

Both learned objectives improved over fixed order at the maximum budget.
The contrastive ranker beat JEPA in every paired seed. Native Lean
`omega` also solved all 24 in a separate symbolic calibration; it does not
use the shared action space, so its result is not in the matched table.

**Decision:** keep the JEPA idea open, but do not scale this one-step cosine
objective just because it beats fixed order. Next, compare short
action-conditioned rollouts against a direct proof-progress ranker and a
strong symbolic strategy on fresh, mechanically checked families.
One-step retrieval and embedding variance are diagnostics, not the target.
The JSON receipt includes wall time, per-goal check counts, latent diagnostics,
and proof hashes. The Lean files are the exact produced solution chains.
