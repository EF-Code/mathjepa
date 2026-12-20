import Mathlib.Analysis.InnerProductSpace.Spectrum
import Mathlib.Topology.MetricSpace.ProperSpace

open Filter Topology

/- Post-hoc failure diagnostic only. This theorem is not counted in any score. -/
theorem bind_subsequence_arguments {X : Type*} [MetricSpace X]
    (p : ℕ → X) (φ : ℕ → ℕ) (r : X)
    (hp : CauchySeq p) (hφ : StrictMono φ)
    (hlim : Tendsto (p ∘ φ) atTop (𝓝 r)) : Tendsto p atTop (𝓝 r) := by
  fail_if_success apply tendsto_nhds_of_cauchySeq_of_subseq
  exact tendsto_nhds_of_cauchySeq_of_subseq hp hφ.tendsto_atTop hlim

#print axioms bind_subsequence_arguments
