# ProofJEPA fusion pilot: attention, adaptive spread, and actual tactic composition

The PhD researcher is [Junhan Sun](https://davidsunok.github.io/). His [SADL paper](https://arxiv.org/abs/2611.21596) penalizes insufficient encoder supply relative to projector demand. We tested a small **SADL-inspired surrogate**, not SADL itself: compare normalized centered energy before and after projection, detach the demand term, and add a one-sided squared pressure to the encoder only when it falls short. The real paper additionally models excitation and transmission with different statistics. [CLEAR-LeWM](https://github.com/DavidSunok/CLEAR-LeWM) motivates predefined budgets, controls, and auditable end-task scores rather than claiming an embedding diagnostic is the task.

## Design

- A nearly parameter-matched comparison: clause pooling (28,276 parameters) vs. a 4-head self-attention block over Lean goal/hypothesis clauses (28,324). The latter is a small non-autoregressive Transformer-style encoder. Both predict action-conditioned successor embeddings, with EMA targets and no token prediction or pretraining.
- Four training configurations, each with three paired seeds. Both losses use the same variance/covariance terms; only the adaptive arm adds the upstream spread term. Evaluation crosses root-only vs. two-step composition and model-only vs. a fixed mixture with training-state retrieval, plus four non-neural controls. **12 checkpoints, 52 search policies.**
- 1,459 observed Lean transitions from 76 of 77 authored training statements. The [locked chapter-4 Rudin split](lock.json) contains 16 unseen ProofNet-Verified statements. One timed out before a complete graph could be recorded and remained in the denominator; no replacement was selected. Policy rankings only see the current Lean state and available action alphabet; the precomputed response is exposed after charging an attempt. This is bounded graph replay, not a matched elapsed-time claim. One admitted-looking trace had unresolved metavariables and was rejected by fresh kernel replay.
- The planner forecasts selected legal-shape prefixes and a follow-up closure in latent space, then re-scores on the actual intermediate Lean state when it executes a prefix. It does not treat forecasts as proofs. All counted proof scripts passed the same audit in two independent Lean processes; each candidate elaboration rolls back its environment.

## Results

| Policy | After 1 attempted action | After 2 | After 12 |
| --- | ---: | ---: | ---: |
| Training-fixed order | 0/16 | 2/16 | 2/16 |
| State retrieval, root-only | 0/16 | 2/16 | 2/16 |
| Pooling + adaptive spread, model only (three seeds) | 0–2/16 | 0–2/16 | 2/16 |
| Attention + adaptive spread, model only (three seeds) | 0–1/16 | 0–2/16 | 2/16 |

The audited ceiling was **2/16** for both search depths. Composition found an alternative proof for 164, not an additional solved statement. The same two claims, continuous images of closures and composition of uniformly continuous maps, were already reachable via library lookup without composition. One pooling/adaptive seed found both in one attempt, an improvement in ordering for that seed, not in coverage or an effect that repeated across seeds. The adaptive penalty fired in 37 of 1,152 adaptive updates (about 3.2%), and the projected held-out effective ranks were clustered around 1.6–1.7. This tests a narrow surrogate, not whether full SADL works for mathematics.

An exploratory action diagnostic compared different nonfailed next states at the same source. Across 70 ordered comparisons on nine goals, actual actions gave lower prediction error than an alternative in 37–41 comparisons per checkpoint. These comparisons are correlated and are not extra solved problems; the attention checkpoints all scored 41/70 in this probe.

## A verified next direction: change the problem representation

[DomainBridge.lean](DomainBridge.lean) is a hand-designed diagnostic written after seeing the failed proof, not a learned solve or a new benchmark result. It proves the generalized bounded-image statement behind the rejected Rudin #351 candidate. Restricting the function to its domain **as a subtype** exposes a library theorem for total uniformly continuous functions; compact closure and total boundedness close the remaining obligations. Lean accepted the general theorem for proper metric source spaces and its real-valued specialization. Merely reordering the existing tactic slate cannot propose that intermediate representation.

I would add a separate proposal head that predicts **which intermediate goal to create**, in the spirit of Sun's [INTACT](https://arxiv.org/abs/2607.26056) intent-to-action idea, and compare learned proposals to a typed symbolic rule index. Start with subtype restriction, coercion normalization, and rewriting implications to usable lemma interfaces. Freeze new textbook families before trying them. Do not treat this pilot as a test of INTACT itself, or invest in a larger encoder on the evidence of these two reachable goals.

## Reproduce

Use the pinned Mathlib / ProofNet revisions in lock.json, Lean 4.34.0, and PyTorch 2.16.0+cpu. Populate the Mathlib cache for the focused imports in graph.py. Run from the repository root:

```sh
p=experiments/fusion
for phase in train test audit; do
  python "$p/graph.py" "$phase" --mathlib "$MATHLIB" --proofnet "$PROOFNET" --out /tmp/fusion
done
python "$p/model.py" train --out /tmp/fusion
python "$p/model.py" evaluate --out /tmp/fusion
python "$p/action_probe.py" /tmp/fusion
```

[All budgeted results and checked proof hashes](receipt.json) · [Action diagnostic](action-probe.json)
