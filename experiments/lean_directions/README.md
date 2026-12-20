# Lean premise directions and deferred typeclass synthesis

The earlier ProofJEPA probe retained only unmodified indexed names. This separate experiment uses Lean 4.34's [public library-search lemma constructor](https://github.com/leanprover/lean4/blob/v4.34.0/src/Lean/Meta/Tactic/LibrarySearch.lean) and keeps (name, direction) as a candidate identity. It independently toggles Lean's existing deferred synthesis setting. Neither behavior is new to Lean, and no MathJEPA weights changed.

## Controlled checks

The imported fixtures independently exercise both orientations of an equivalence, exposing a typeclass obligation when strict application rejects, and an interaction that requires both directions and deferred synthesis. Raw and wrong-direction negative controls are asserted. The four canaries compiled twice; the two direction checks require no axioms and the two class-evidence proofs use only Classical.choice. A separate audit test rejected an intentional sorry and checked declaration rollback.

## Frozen textbook comparison

All ten locked Munkres statements elaborated. Each arm had up to 12 candidate actions and the same per-candidate heartbeat cap. The expanded index can contain different candidates within that cap. Native exact? was checked at a separate bounded heartbeat budget and does not have a comparable candidate count. All four accepted proof scripts passed two independent audits.

| Arm | Kernel-accepted goals |
| --- | ---: |
| Raw index, strict synthesis | 1/10 |
| Raw index, deferred synthesis | 1/10 |
| Equivalence directions, strict synthesis | 1/10 |
| Equivalence directions, deferred synthesis | 1/10 |
| Native exact? (separate control) | 2/10 |

All four proposed-search arms found #114 at rank one. Deferred synthesis increased raw-arm applications reaching the closer from 39 to 46 without a new checked theorem. Application and closure needed to be measured separately. Timings in the [receipt](receipt.json) are sequential per-attempt observations, not clean end-to-end comparisons.

**Rank-cap diagnosis.** On #113, native Lean used Continuous.min. The ordinary indexed lookup contained that name at zero-based position 23 of 226, outside the top-12 proposal set. A separate, after-the-fact certificate explicitly applied that same lemma with the ordinary strict mode and shared closer; Lean accepted it. That diagnostic is not scored or a learned solve. Keep the verified modes available for later experiments, but do not promote them: improving candidate recall without paying for many more failed closures is the next test.

## Reproduce

Use the pinned Lean, Mathlib, and ProofNet revisions in [lock.json](lock.json). Cache the focused Mathlib imports listed in run.py and run from this folder.

```sh
LEAN_PATH=. lean -o Inputs.olean Inputs.lean
LEAN_PATH=. lean -o Directions.olean Directions.lean
LEAN_PATH=. lean Canary.lean
python run.py --mathlib "$MATHLIB" --proofnet "$PROOFNET" --out /tmp/proofjepa-directions
python diagnose_113.py --mathlib "$MATHLIB" --proofnet "$PROOFNET" --out /tmp/proofjepa-directions
```
