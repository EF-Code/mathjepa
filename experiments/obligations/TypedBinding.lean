import Mathlib.Analysis.InnerProductSpace.Spectrum
import Mathlib.Topology.MetricSpace.ProperSpace

open Filter Topology

-- Post-hoc diagnostic: the local cofinality rule was added after examining this miss.
-- No hypothesis names are supplied to the argument binder by the caller.
syntax "premise_bind3 " term : tactic
macro_rules
  | `(tactic| premise_bind3 $head:term) =>
    `(tactic| exact $head
      (by assumption)
      (by first | assumption | exact StrictMono.tendsto_atTop (by assumption))
      (by assumption))

theorem bind_subsequence_arguments {X : Type*} [MetricSpace X]
    (p : ℕ → X) (φ : ℕ → ℕ) (r : X)
    (hp : CauchySeq p) (hφ : StrictMono φ)
    (hlim : Tendsto (p ∘ φ) atTop (𝓝 r)) : Tendsto p atTop (𝓝 r) := by
  fail_if_success apply tendsto_nhds_of_cauchySeq_of_subseq
  premise_bind3 tendsto_nhds_of_cauchySeq_of_subseq

#print axioms bind_subsequence_arguments
