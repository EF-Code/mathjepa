# Research notes

## What has already been tried

[Predicting the Next State Is Not Enough: JEPA Representations for Lean Theorem
Proving](https://arxiv.org/abs/2609.32908)
([alphaXiv](https://www.alphaxiv.org/abs/2609.32908)) is the closest prior.
It used a pretrained tactic proposer and ranked verified successors. A
stronger local-retrieval result did not translate to more solved theorems
than proposer ordering. ProofJEPA is not a claim to be the first JEPA for
Lean. The distinct test here is scratch training, symbolic proposals,
ranking before applying moves, and checked endpoint success at a fixed budget.

## Design choices from papers, code, and documentation

| Reference | Consequence for MathJEPA |
| --- | --- |
| [I-JEPA](https://arxiv.org/abs/2301.08243) | Predict a representation instead of reconstructing a surface token sequence. |
| [V-JEPA 2](https://arxiv.org/abs/2506.09985) and [official implementation](https://github.com/facebookresearch/vjepa2) | Explicitly condition on a candidate action; separate predicted and actually executed transitions. |
| [LeJEPA](https://arxiv.org/abs/2511.08544) and [official implementation](https://github.com/galilai-group/lejepa) | Measure embedding variance and collapse separately from problem-solving; evaluate stronger regularization as a later ablation. This pilot does not implement SIGReg. |
| [Peano on alphaXiv](https://www.alphaxiv.org/abs/2211.15864) | Start with a finite, inspectable action space so a generator is not a confound. |
| [LeanProgress](https://arxiv.org/abs/2502.17925) and [official implementation](https://github.com/lean-dojo/LeanProgress) | Next comparator: progress supervision with the same state inputs and search budget. This pilot matches one-step contrastive training, not a native progress model. |
| [Lean REPL](https://github.com/leanprover-community/repl) and [LeanInteract](https://github.com/augustepoiroux/LeanInteract) | Next environment: pin a Lean version and log executed state transitions with full hypotheses rather than guessing them from proof text. |
| [GenoJEPA](https://doi.org/10.64898/2026.04.02.716255), closest verified match to the supplied name | Transfer only the domain-independent evaluation idea: test compact frozen representations on targeted probes and separately test end-to-end performance under matched budgets. Do not treat probe success as proof-planning evidence. The exact title ‘Genome-JEPA’ was not confirmed. |

## Bar for expansion

Move from the synthetic smoke test to typed interactive Lean states only
after the pipeline verifies cleanly. Freeze genuinely distinct problem families
before training, add symbolic and pretrained search controls, distinguish
prospective ranking from post-execution scoring, test goal-distance and
multi-step rollout separately, and report wall time as well as charged calls.
Do not interpret lower latent loss, a shallow rank gain, or a synthetic
win as frontier performance.
