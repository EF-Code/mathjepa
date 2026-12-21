# Does MathJEPA improve theorem selection?

This test isolates ranking, not open-ended generation. Every arm receives the same indexed (lemma, anchor) proposals. The learned rankers see the elaborated initial goal and lemma type, but neither the action outcome nor the proof. The primary symbolic policy combines native Lean index order and typed text relevance; each ordering is also scored separately. Three from-scratch seeds reuse the earlier architecture and training data.

The [protocol](lock.json) was committed before execution. The primary budget is four attempted candidates, each with the same 48,000-heartbeat apply and 48,000-heartbeat closure caps. This is a matched attempt/heartbeat-cap comparison, not a wall-clock benchmark. The full pool is exhausted offline to measure coverage; that oracle is not a solving policy. Each success used for scoring replays in two clean Lean processes and is checked for nonstandard axioms, including `sorryAx`. Native `exact?` is a separate diagnostic, not a shared-pool arm.

### Authored controls

Shared-pool coverage after replay: **26/30** (48 certified pointwise candidates across 792 attempted, 2 audits). Coverage met the prespecified minimum.

| Policy | 1 attempt | 2 | **4** | 8 | 16 | 32 | 96 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lean index | 14 | 17 | 19 | 19 | 24 | 25 | 26 |
| Typed lexical | 15 | 17 | 19 | 21 | 25 | 26 | 26 |
| Symbolic rank fusion | 12 | 19 | 20 | 21 | 26 | 26 | 26 |
| JEPA seed 17 | 1 | 3 | 9 | 15 | 24 | 25 | 26 |
| JEPA seed 29 | 3 | 8 | 11 | 15 | 21 | 23 | 26 |
| JEPA seed 43 | 1 | 2 | 8 | 14 | 21 | 22 | 26 |
| Terminal-only seed 17 | 2 | 3 | 4 | 12 | 23 | 25 | 26 |
| Terminal-only seed 29 | 2 | 3 | 6 | 12 | 22 | 24 | 26 |
| Terminal-only seed 43 | 2 | 5 | 9 | 15 | 22 | 23 | 26 |
| Shuffled seed 17 | 1 | 3 | 10 | 13 | 20 | 23 | 26 |
| Shuffled seed 29 | 2 | 3 | 7 | 10 | 21 | 24 | 26 |
| Shuffled seed 43 | 2 | 4 | 7 | 14 | 18 | 25 | 26 |

At four attempts, the strongest measured symbolic order was `rrf`.

- JEPA seed 17: 0 JEPA-only and 11 symbolic-only goals.
- JEPA seed 29: 1 JEPA-only and 10 symbolic-only goals.
- JEPA seed 43: 0 JEPA-only and 12 symbolic-only goals.

Native `exact?` separately replayed 24/30 goals.

### Fresh Munkres textbook

Shared-pool coverage after replay: **2/20** (3 certified pointwise candidates across 639 attempted, 2 audits). Coverage did not meet the prespecified minimum.

| Policy | 1 attempt | 2 | **4** | 8 | 16 | 32 | 96 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lean index | 1 | 1 | 1 | 2 | 2 | 2 | 2 |
| Typed lexical | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| Symbolic rank fusion | 1 | 1 | 1 | 2 | 2 | 2 | 2 |
| JEPA seed 17 | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| JEPA seed 29 | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| JEPA seed 43 | 0 | 0 | 2 | 2 | 2 | 2 | 2 |
| Terminal-only seed 17 | 0 | 1 | 1 | 2 | 2 | 2 | 2 |
| Terminal-only seed 29 | 0 | 0 | 1 | 2 | 2 | 2 | 2 |
| Terminal-only seed 43 | 0 | 0 | 1 | 2 | 2 | 2 | 2 |
| Shuffled seed 17 | 0 | 0 | 1 | 1 | 2 | 2 | 2 |
| Shuffled seed 29 | 1 | 1 | 1 | 2 | 2 | 2 | 2 |
| Shuffled seed 43 | 0 | 1 | 1 | 2 | 2 | 2 | 2 |

At four attempts, the strongest measured symbolic order was `typed-lexical`.

- JEPA seed 17: 0 JEPA-only and 0 symbolic-only goals.
- JEPA seed 29: 0 JEPA-only and 0 symbolic-only goals.
- JEPA seed 43: 0 JEPA-only and 0 symbolic-only goals.

Native `exact?` separately replayed 3/20 goals.

## Decision

No learned arm is promoted on the basis of a coverage-limited textbook panel.
The prespecified continuation gate did not pass on the coverage-qualified authored panel.
The results apply to this action-conditioned latent ranker and candidate search, not to JEPA-style mathematical reasoning in general.

Textbook #121 failed to elaborate under the locked imports: its sphere subtype had no negation instance. It remained an unresolved item in the full denominator. A provisional trace row was excluded from scored successes by replay.

The three from-scratch models each used 1,612 transitions from 77 training roots. A clean canary separately accepted an ordinary proof, rejected a deliberate proof with `sorry`, and confirmed the audited declaration was rolled back.

## Reproduce

Check out the revisions in [lock.json](lock.json), install CPU PyTorch 2.16.0, and put the pinned Lean and Lake on PATH. From the Mathlib checkout, prefetch the imports named in [imports.txt](imports.txt) using its ordinary `lake exe cache get` command. From the MathJEPA root:

```sh
p=experiments/rank_isolation
out=/tmp/mathjepa-rank-isolation
python "$p/run.py" train --mathlib "$MATHLIB" --proofnet "$PROOFNET" --out "$out"
python experiments/obligations/model.py train --out "$out"
python "$p/run.py" trace --mathlib "$MATHLIB" --proofnet "$PROOFNET" --out "$out"
python "$p/run.py" audit --mathlib "$MATHLIB" --proofnet "$PROOFNET" --out "$out"
python "$p/score.py" ranks --out "$out"
python "$p/score.py" compare --out "$out"
```

[Per-problem ranks, training metadata, and verified scripts](receipt.json).
