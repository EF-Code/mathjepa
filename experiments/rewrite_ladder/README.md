# ProofJEPA: rewrite difficulty and zero-shot transfer

Trained 46,360-parameter models from random initialization (three seeds per objective). The JEPA arms used latent prediction without token prediction, pretraining, or task reward. Lean 4.34.0 audited all 8,880 distinct transitions in 3,600 training trajectories. The two suites contain 120 frozen evaluation statements. Lean audited every produced proof twice during the runs, rejecting an intentional `sorryAx` sentinel. A separate receipt replay reconstructs the exact same source and checks its hash and axioms.

## Nat: 72 goals

The three tiers are shortest distances in the allowed rewrite graph, not difficulty for a human or for unrestricted Lean. Each contains 24 statements across addition, multiplication, and mixed expressions. No training tree has more than four leaves; test trees have five or six.

Lean-accepted at **128** charged symbolic rewrite applications:

| Ranker / search | 1–2 steps | 3–4 steps | 5–8 steps | Overall |
|---|---:|---:|---:|---:|
| Fixed-order breadth-first | 24 | 4 | 0 | 28 / 72 |
| Bidirectional breadth-first | 24 | 24 | 1 | 49 / 72 |
| One-step JEPA | 19–21 | 14–16 | 4–7 | 39–43 / 72 |
| Three-step JEPA, one-step scoring | 17–20 | 14–15 | 4–6 | 36–40 / 72 |
| Three-step JEPA, with two-step scoring | 18–21 | 13–15 | 4 | 37–38 / 72 |
| Direct proof-progress ranker | 13–17 | 6–10 | 0–2 | 21–25 / 72 |

Ranges are across the same three seeds, not confidence intervals. One-step JEPA found more hard-tier proofs than bidirectional search in every seed, especially on mixed expressions, but lost overall. It also took roughly 0.52–0.84 s to search the suite versus 0.013 s for bidirectional search, before certificate checking. Wall time is descriptive, not a matched-compute contest. Unrestricted native Lean `ac_rfl` separately solved **72/72**: these are useful diagnostic puzzles, not hard general mathematics.

## Transfer: 48 goals, no weight updates

The same Nat-trained weights search list append and mixed Boolean AND/OR. The bridge maps their operators to the already known action vocabulary and masks illegal operations (notably, append cannot commute). This is transfer of a search heuristic under a known rule mapping, not learning a new rule or proposing proofs for arbitrary Lean statements.

| Ranker / search | List append | Boolean AND/OR | Overall |
|---|---:|---:|---:|
| Fixed breadth-first | 21 / 24 | 13 / 24 | 34 / 48 |
| Bidirectional breadth-first | 24 / 24 | 21 / 24 | 45 / 48 |
| One-step JEPA | 24 / 24 | 17–21 / 24 | 41–45 / 48 |
| Three-step JEPA, one-step scoring | 24 / 24 | 18–20 / 24 | 42–44 / 48 |
| Three-step JEPA, with two-step scoring | 24 / 24 | 17–20 / 24 | 41–44 / 48 |
| Direct proof-progress ranker | 24 / 24 | 12–15 / 24 | 36–39 / 48 |

The strongest one-step seed tied bidirectional overall (45/48), but no seed exceeded it. This rollout searched only disjoint second actions whose legality was already known; a negative result here does not rule out other multistep policies.

## Decision

Keep the one-step checkpoint as a candidate for reranking after cheaper search, not as the default solver. On a fresh split, test whether a portfolio can keep the symbolic baseline's easy wins and add harder proofs under the **same total wall time**, and move to statement-only Lean goals where simple normalization is not sufficient. Don't scale the current rollout or describe this as frontier performance.

## Reproduce

From the repository root with PyTorch 2.16.0+cpu, substitute the pinned Lean executable for `$LEAN`:

```sh
p=experiments/rewrite_ladder
python -m experiments.rewrite_ladder.test_ladder
python -m experiments.rewrite_ladder.run --lean "$LEAN" --holdout "$p/holdout.json" --out /tmp/proofjepa-nat
python -m experiments.rewrite_ladder.transfer run --lean "$LEAN" --holdout "$p/transfer-holdout.json" --checkpoints /tmp/proofjepa-nat/checkpoints --out /tmp/proofjepa-transfer
python -m experiments.rewrite_ladder.replay --lean "$LEAN"
python -m experiments.rewrite_ladder.calibrate --lean "$LEAN" --holdout "$p/holdout.json"
```

The compact receipts ([Nat](nat-results.json), [transfer](transfer-results.json)) record each arm's original order, elapsed search time, proof hash, and rows of `[goal_id, applications_used, exact_action_path_or_null]`. They contain the full data to score @16, @48, and @128 and to replay every Lean proof without retraining or using a replacement tactic. Charged applications are symbolic; they are not calls to Lean. Native calibration is outside that budget.
