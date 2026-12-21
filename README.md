# MathJEPA

> **Project status: retired (December 2026).** No further development is planned. This repository preserves the experiments and Lean replay scripts.
>
> The [final controlled comparison](experiments/rank_isolation) gave the same candidates and four attempts per problem to both methods. Symbolic ranking solved **20/30** problems; the three JEPA runs solved **8–11/30**. Both approaches reached **2/20** on a separate textbook set, where only two problems had a verified solution in the shared candidate pool. The results do not rule out other JEPA designs.

**MathJEPA** investigates whether a from-scratch, action-conditioned latent
predictor can help solve difficult mathematics without a next-token training
objective. **ProofJEPA** is the first formal-proving system in the project.
No part of the current pilot is a general mathematician or a frontier result.

## First experiment

Proof states are structured natural-number addition expressions. The action
space comprises valid applications of commutativity, associativity in both
directions, and elimination of an additive zero. An encoder and a predictor
learn to predict the embedding of the next state given a proposed action.
The JEPA arm starts from random initialization and uses only latent regression,
an exponential-moving-average target encoder, and a variance/covariance
regularizer. It does not learn token generation or receive target-proof
lengths. Search proposes symbolic actions and ranks them **before applying**
each; Lean verifies the exact selected chain, not a replacement proof.

- Train: 1,800 deduplicated transitions on expressions with three or four
  nonzero leaves. All generated transitions must pass Lean before training.
- Test: 24 frozen five-leaf goals, each at least three edits apart under the
  shared action space. Three paired seeds. This split measures size transfer
  within a synthetic domain, not theorem-family or Mathlib generalization.
- Compare fixed breadth-first order and a matching neural ranker trained
  with a contrastive one-step loss. Same proposals, up to 96 charged
  applications per goal, with results also at 8 and 32. Attempts returning
  to previously seen states still count. Output proof paths are checked
  twice in independent Lean processes and audited for nonstandard axioms.
- Exact symbolic normalizers can solve this elementary domain; the pilot
  checks the experimental plumbing, not competitiveness.

See [research notes](docs/research.md).

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m proofjepa.pilot run --lean /path/to/lean-4.34.0/bin/lean
```

The holdout is committed in advance. Do not regenerate it when rerunning.

The first run is recorded in [the pilot report](experiments/README.md).

## Difficulty ladder and transfer

The [second experiment](experiments/rewrite_ladder) tests 120 frozen goals across three proof-length tiers, including zero-shot transfer to lists and Booleans. It publishes exact Lean replay receipts and compares the trained agents with bidirectional symbolic search.
