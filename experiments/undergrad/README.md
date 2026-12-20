# ProofJEPA: first undergraduate textbook benchmark

We evaluated all 26 Axler exercises in the pinned [ProofNet-Verified dataset](https://github.com/marcusm117/ProofNet-Verified/tree/57c4e00534b242138713909050dcaf2162e34c4b), with the split frozen before training. The learner used 924 real Lean tactic transitions from 77 separately authored statements, not benchmark reference proofs. Three 87,680-parameter models started with random weights and used latent regression to a moving-average encoder, with no next-token objective or pretrained weights. At test time the model ranks twelve fixed Lean tactic recipes from the initial proof state; it does not generate tactics or inspect their results before ranking.

## Results

| Search policy | 1 tactic attempt | 2 attempts | 4 attempts | 8 attempts |
|---|---:|---:|---:|---:|
| Fixed order from training-only greedy coverage | 3 / 26 | 3 / 26 | 3 / 26 | 3 / 26 |
| JEPA seed 17 | 1 / 26 | 3 / 26 | 3 / 26 | 3 / 26 |
| JEPA seed 29 | 1 / 26 | 2 / 26 | 3 / 26 | 3 / 26 |
| JEPA seed 43 | 3 / 26 | 3 / 26 | 3 / 26 | 3 / 26 |

The complete 12-tactic slate covered **3/26** at the locked cap: involutivity of vector negation (15), the orthogonal-complement criterion for a closed subspace (24), and when scalar multiplication gives zero (199). These were closed by ordinary Lean automation with access to existing Mathlib lemmas, not newly discovered proofs. No checkpoint beat the fixed baseline, which already reached the slate ceiling on the first attempt.

Lean replayed 15 successful tactic/problem combinations, covering those three problems, in two independent processes with no trace code in the proofs. A separate rolled-back Lean environment per script prevents citing another candidate's result. The checker rejects every axiom except Lean's standard allowed set; the rollback and a rejection canary were verified separately. Three of 312 attempted applications reached the locked heartbeat limit before a transition could be logged; they count as failures. All 26 initial proof states were visible. Attempts are not elapsed-time-matched because the recipes do different amounts of work.

## What to scale next

Scale the **action space** before scaling weights. Let the system compose actual Lean steps and retrieve relevant lemmas, so it can reach goals beyond the 12 fixed recipes. Then test whether its learned ranking beats a symbolic search portfolio at the same elapsed-time budget on fresh textbook goals, with family-level holdout. This run shows the pipeline works on real textbook statements, not that the model can handle college-level mathematics generally.

## Reproduce

Install PyTorch 2.16.0+cpu, clone the Mathlib and ProofNet-Verified revisions in [lock.json](lock.json), and populate the Mathlib cache using Lean 4.34.0. The run uses the focused imports listed in the receipt. A full Mathlib import was abandoned for runtime before scoring; the formal target statements remained unchanged.

```sh
python experiments/undergrad/run.py --mathlib /path/to/mathlib4 --proofnet /path/to/ProofNet-Verified --out /tmp/mathjepa-undergrad
python experiments/undergrad/replay.py --mathlib /path/to/mathlib4 --proofnet /path/to/ProofNet-Verified --out /tmp/mathjepa-undergrad-proofs
```

[Per-goal rankings, verified certificate hashes, and candidate details](results.json).
