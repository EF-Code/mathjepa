# ProofJEPA: typed premise selection and intermediate goals

The previous run could rank only a dozen fixed tactic recipes. This pilot asks if a learner can choose an imported theorem whose application creates useful subgoals. It uses the [Lean 4.34 library index underlying exact?](https://github.com/leanprover/lean4/blob/v4.34.0/src/Lean/Meta/Tactic/LibrarySearch.lean), without using its answer as a training label at test time. Candidate actions comprise a lemma and whether to introduce binders first. Rankers see only the current proof state and the candidate lemma's statement. Executing the proposal records the actual Lean subgoals; a separate shared tactic attempts to discharge them. None of the rankers can see those resulting test subgoals before choosing the proposal. This is offline replay at matched proposal counts, not matched wall time.

Three 87,440-parameter JEPA models trained from random weights on 1,612 transitions from 77 independently authored statements. The network takes a lemma's type, not its ID, and predicts the latent state after applying it. No reference proofs, pretrained weights, language-model objective, or success labels are used in the loss. A separate inference variant scores the prediction by proximity to 167 post-application states the closer had reached successfully on training.

## Primary: 18 fresh Rudin problems

All 18 [ProofNet-Verified](https://github.com/marcusm117/ProofNet-Verified) chapter-2/3 statements were loaded, using the dataset and Mathlib revisions in [the frozen protocol](lock.json). We attempted 261 proposals, 224 of them occurrences of lemmas not proposed in training. 33 proposals reached a state with open subgoals, but the common closer finished none. The complete pool, both symbolic orderings, all six JEPA ranking policies, and separate native exact? and aesop controls each solved **0/18** under the specified limits. Per-tactic timeouts counted as failures rather than erasing textbook statements. This is a proposal-and-discharge coverage failure: it does not tell us which ranker is best on the fresh distribution.

## Seen positive controls

A separate calibration used five previously solved statements. Two fresh Lean audits agreed on 21 native or candidate-script certificates, including ten scripts that first created an open obligation and then closed it. The audit rejected a deliberate placeholder in a separate canary and rolled back each certificate to prevent it from helping another.

| Ranker | By 1 attempt | By 4 | By 32 |
| --- | ---: | ---: | ---: |
| Lean index, original order | 3/5 | 3/5 | 5/5 |
| Text similarity | 2/5 | 5/5 | 5/5 |
| JEPA, terminal closeness (three seeds) | 0–1/5 | 1–2/5 | 5/5 |
| JEPA, closable-state closeness (three seeds) | 0/5 | 1–3/5 | 5/5 |

These are known positives, not new solves or a representative benchmark. The cheap text ranking was stronger at the four-attempt budget.

## Verified failure mode: a relevant lemma, but unbound arguments

For Rudin #162, the index had already retrieved the right Cauchy-subsequence lemma at position three. Bare apply fails; supplying the Cauchy hypothesis, a cofinality proof derived from strict monotonicity, and the subsequence limit explicitly succeeds. [ArgumentBinding.lean](ArgumentBinding.lean) verifies both sides. [TypedBinding.lean](TypedBinding.lean) verifies a small follow-up tactic that fills the three argument slots without being given the local hypothesis names, using a handwritten cofinality rule for the middle slot. This was built after inspecting the miss; it does not count as a held-out model solve.

The next question is whether **typed argument binding plus small forward deductions** raises the coverage ceiling on a fresh set. Compare a symbolic binder to learned argument proposals first. Do not spend more on ranking the same unbound lemma names.

## Reproduce

Use the Lean, Mathlib, and ProofNet revisions in lock.json, a populated Mathlib cache, and PyTorch 2.16.0+cpu.

```sh
p=experiments/obligations
for phase in train test audit; do
  python "$p/graph.py" "$phase" --mathlib "$MATHLIB" --proofnet "$PROOFNET" --out /tmp/obligations
done
python "$p/model.py" train --out /tmp/obligations
python "$p/model.py" evaluate --out /tmp/obligations
```

[Fresh test receipt](receipt.json) · [Seen calibration receipt](seen-receipt.json)
