"""Independent, deliberately one-step-friendly undergraduate control statements."""
TOP = "(X Y Z : Type*) [TopologicalSpace X] [TopologicalSpace Y] [TopologicalSpace Z]"
MET = "(X Y : Type*) [MetricSpace X] [MetricSpace Y]"
REAL = "(f g : ℝ → ℝ) (x a b : ℝ)"
SEQ = "(u v : ℕ → ℝ) (a b : ℝ)"
SET = "(X : Type*) (A B C : Set X) (x : X)"
groups = {
    "topology": [
        TOP + " (f : X → Y) (g : Y → Z) (hf : Continuous f) (hg : Continuous g) : Continuous (fun x => g (f x))",
        TOP + " (f : X → Y) (B : Set Y) (hf : Continuous f) (hB : IsClosed B) : IsClosed (f ⁻¹' B)",
        TOP + " (f : X → Y) (B : Set Y) (hf : Continuous f) (hB : IsOpen B) : IsOpen (f ⁻¹' B)",
        TOP + " (A B : Set X) (hA : IsClosed A) (hB : IsClosed B) : IsClosed (A ∪ B)",
        TOP + " (A B : Set X) (hA : IsOpen A) (hB : IsOpen B) : IsOpen (A ∩ B)",
        TOP + " (A : Set X) : IsClosed (closure A)",
    ],
    "metric": [
        MET + " (x y z : X) : dist x z ≤ dist x y + dist y z",
        MET + " (x y : X) : dist x y = dist y x",
        MET + " (x y : X) (h : dist x y = 0) : x = y",
        MET + " (x y : X) : 0 ≤ dist x y",
        MET + " (f : X → Y) (h : UniformContinuous f) : Continuous f",
        MET + " (f : X → Y) (h : Isometry f) : Continuous f",
    ],
    "calculus": [
        REAL + " (hf : HasDerivAt f a x) (hg : HasDerivAt g b x) : HasDerivAt (fun t => f t + g t) (a + b) x",
        REAL + " (hf : HasDerivAt f a x) (hg : HasDerivAt g b x) : HasDerivAt (fun t => f t - g t) (a - b) x",
        REAL + " (h : HasDerivAt f a x) : HasDerivAt (fun t => - f t) (- a) x",
        REAL + " (h : HasDerivAt f a x) : DifferentiableAt ℝ f x",
        REAL + " (h : DifferentiableAt ℝ f x) : ContinuousAt f x",
        REAL + " (hf : Differentiable ℝ f) (hg : Differentiable ℝ g) : Differentiable ℝ (fun t => f t * g t)",
    ],
    "limits": [
        SEQ + " (hu : Tendsto u atTop (𝓝 a)) (hv : Tendsto v atTop (𝓝 b)) : Tendsto (fun n => u n + v n) atTop (𝓝 (a + b))",
        SEQ + " (hu : Tendsto u atTop (𝓝 a)) (hv : Tendsto v atTop (𝓝 b)) : Tendsto (fun n => u n * v n) atTop (𝓝 (a * b))",
        SEQ + " (hu : Tendsto u atTop (𝓝 a)) : Tendsto (fun n => -u n) atTop (𝓝 (-a))",
        SEQ + " (hu : Tendsto u atTop (𝓝 a)) (hv : Tendsto u atTop (𝓝 b)) : a = b",
        SEQ + " : Tendsto (fun _ : ℕ => a) atTop (𝓝 a)",
        SEQ + " (hu : Tendsto u atTop (𝓝 a)) : CauchySeq u",
    ],
    "compactness": [
        TOP + " [T2Space X] (A : Set X) (ha : IsCompact A) : IsClosed A",
        TOP + " (A B : Set X) (ha : IsCompact A) (hb : IsCompact B) : IsCompact (A ∪ B)",
        TOP + " (A : Set X) (f : X → Y) (ha : IsCompact A) (hf : Continuous f) : IsCompact (f '' A)",
        TOP + " (A B : Set X) (ha : IsCompact A) (hb : IsClosed B) : IsCompact (A ∩ B)",
        TOP + " (A : Set X) (B : Set Y) (ha : IsCompact A) (hb : IsCompact B) : IsCompact (A ×ˢ B)",
        TOP + " [CompactSpace X] : IsCompact (Set.univ : Set X)",
    ],
}
