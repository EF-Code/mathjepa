# Cross-project proof recovery

This is a change to ProofJEPA's symbolic proof layer, not to its checkpoints.

- **ZetaReplay:** keep fresh statements separate from previously diagnosed problems. Split the failure at the actual decision boundary: imported lemma rejected by apply, opens obligations, closes directly, or reaches a kernel-checked whole proof after repair.
- **Gödel:** budget the candidate search. Replay each successful proof script in two independent Lean processes with a rolled-back environment per certificate. A deliberate placeholder was rejected; valid certificates still checked before and after it. This ports the verification discipline, not the paused open-problem search.
- **Mechanism Twins:** compare the same goals, imported candidates, initial Lean state, and per-candidate heartbeat cap. Isolate explicit argument binding from the fixed fact bank, then remove one fact at a time from a recovered recipe. This tests a specific intervention, not just two different agents' overall scores.

## Matched outcome

All 14 fresh Pugh exercises and all 18 seen Rudin chapter-2/3 regressions are selected by metadata from [ProofNet-Verified](https://github.com/marcusm117/ProofNet-Verified) at the frozen revision. Reference proofs were not used. Pugh #324 did not produce a complete trace in this run window; the fresh receipt uses a recovery checkpoint of the completed logs, preserves the locked denominator, and marks that statement unresolved. The three arms share each candidate and a 60,000-heartbeat evaluation cap. Matched candidate limits are not matched elapsed runtime. Untraced statements, if any, remain in the denominator. The observed index returned 192 candidate occurrences for 13/14 fresh states and 261 for 18/18 regression states.

| Arm | Fresh @8 | Fresh @32 | Seen @8 | Seen @32 |
|---|---:|---:|---:|---:|
| Raw apply + close | 3/14 | 3/14 | 0/18 | 0/18 |
| Explicit slots, local facts | 1/14 | 1/14 | 0/18 | 0/18 |
| Explicit slots + forward facts | 1/14 | 1/14 | 1/18 | 1/18 |

Fresh fact-over-apply wins: none. Fresh apply-over-fact wins: 137, 322. Seen fact-over-apply wins: 162.

## Paired fact-removal replay

Fresh: No proof was recovered by fact binding over local binding.

Seen: Goal 162: the exact recipe using tendsto_nhds_of_cauchySeq_of_subseq failed when removing StrictMono.tendsto_atTop under the same isolated replay.

Necessity here refers only to the particular tactic recipe and bounded replay, not to the mathematics requiring that library theorem.

On the earlier [frozen ProofJEPA scores](https://github.com/EF-Code/mathjepa/blob/2a9a5d9f48e64fba8fe38254f9585f2a34ba0fd8/experiments/obligations/receipt.json) for Rudin #162, four of six JEPA settings ranked this exact lemma first, versus third in index order. This is a retrospective lemma-name cross-check on a seen case, not a rerun or evidence of a learned solve.

## Costed fallback

The secondary rejection-triggered policy charges an additional candidate-arm attempt for each repair retry. It uses identical candidate ordering and reads refusal only after paying for the baseline. At budget 32, fresh apply-only vs. repair fallback is 3 vs. 3; seen is 0 vs. 1. Total charged attempts across the displayed fresh cases were 159 vs. 282, and across the seen cases 261 vs. 469. The repair arm is not on by default.

## Reproduction

Use the pinned Lean v4.34.0, Mathlib, and dataset in [lock.json](lock.json), with the focused Mathlib modules in run.py cached. From this directory:

```sh
for split in fresh regression; do
  python run.py "$split" --mathlib "$MATHLIB" --proofnet "$PROOFNET" --out "/tmp/cross-$split"
  python ablate.py "$split" --mathlib "$MATHLIB" --proofnet "$PROOFNET" --out "/tmp/cross-$split"
  python portfolio.py "/tmp/cross-$split"
done
```

[Fresh results](fresh.json) · [Seen regression](regression.json) · [Ablation and paid fallback receipts](diagnostics.json)
