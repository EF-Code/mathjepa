import Mathlib.Topology.MetricSpace.ProperSpace
import Mathlib.Topology.MetricSpace.Bounded
import Mathlib.Topology.UniformSpace.UniformEmbedding

open Set

/-!
Exploratory proof-design diagnostic, not a learned solve or a held-out result.
Reframe a restricted map as a total map on the subtype of its domain.
This exposes library lemmas about uniformly continuous images of totally bounded sets.
-/
theorem bounded_image_via_domain_subtype {X Y : Type*} [MetricSpace X] [MetricSpace Y]
    [ProperSpace X] {s : Set X} {f : X → Y}
    (hf : UniformContinuousOn f s) (hs : Bornology.IsBounded s) :
    Bornology.IsBounded (f '' s) := by
  have ht : TotallyBounded s := hs.isCompact_closure.totallyBounded.subset subset_closure
  have hpre : TotallyBounded ((fun x : s => x.val) ⁻¹' s) :=
    totallyBounded_preimage isUniformEmbedding_subtype_val.isUniformInducing ht
  have he : ((fun x : s => x.val) ⁻¹' s) = Set.univ := by
    ext x
    exact iff_of_true x.property (Set.mem_univ x)
  have huniv : TotallyBounded (Set.univ : Set s) := he ▸ hpre
  have himage : TotallyBounded (s.domRestrict f '' Set.univ) :=
    huniv.image hf.restrict
  have hEq : s.domRestrict f '' Set.univ = f '' s := by
    ext y
    constructor
    · rintro ⟨x, _, rfl⟩
      exact ⟨x.val, x.property, rfl⟩
    · rintro ⟨x, hx, rfl⟩
      exact ⟨⟨x, hx⟩, Set.mem_univ _, rfl⟩
  rw [← hEq]
  exact himage.isBounded

example (s : Set ℝ) (f : ℝ → ℝ) (hf : UniformContinuousOn f s)
    (hs : Bornology.IsBounded s) : Bornology.IsBounded (f '' s) :=
  bounded_image_via_domain_subtype hf hs

#print axioms bounded_image_via_domain_subtype
