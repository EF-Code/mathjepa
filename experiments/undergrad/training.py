"""Independently authored training statement generator, no ProofNet dependency."""

def statements():
    base=[]
    generic = "(K V W U : Type*) [Field K] [AddCommGroup V] [Module K V] [AddCommGroup W] [Module K W] [AddCommGroup U] [Module K U]"
    lm="(f : V →ₗ[K] W) (g : V →ₗ[K] W) (l : W →ₗ[K] U)"
    for operation in [
      "f (u + v) = f u + f v", "f (u - v) = f u - f v",
      "f (r • u) = r • f u", "f (-u) = -f u",
      "f (u + v - u) = f v", "f (0 • u + v) = f v",
      "f (u + 0) = f u", "l (f (u+v)) = l (f u) + l (f v)",
      "(f + g) u = f u + g u", "l (f (r • u)) = r • l (f u)",
      "(l.comp f) u = l (f u)", "(l.comp (f+g)) u = l (f u) + l (g u)",
      "f u = f v → l (f u) = l (f v)", "u = v → (f+g) u = (f+g) v",
      "f = g → (l.comp f) = (l.comp g)",
      "(∀ x, f x = g x) → (l.comp f) = (l.comp g)",
      "(∀ x, f x = g x) → f = g",
      "f = g ↔ g = f"
    ]:
        base.append(f"{generic} {lm} (u v : V) (r : K) : {operation}")
    for operation in [
      "u ∈ S → v ∈ S → u+v ∈ S", "u ∈ S → v ∈ S → u-v ∈ S",
      "u ∈ S → r • u ∈ S", "(0:V) ∈ S", "u ∈ S → -u ∈ S",
      "u ∈ S ⊓ T ↔ u ∈ S ∧ u ∈ T", "S ⊓ T = T ⊓ S", "S ⊔ T = T ⊔ S",
      "u ∈ S → u ∈ S ⊔ T", "u ∈ S ⊓ T → u ∈ S",
      "S ≤ T → u ∈ S → u ∈ T", "u ∈ S → u ∈ T → u ∈ S ⊓ T",
      "S ⊓ S = S", "S ⊔ S = S", "S ≤ T → S ⊓ T = S",
      "u ∈ S → r • u + r • u ∈ S",
      "u ∈ S → v ∈ S → r • u + r • v ∈ S"
    ]: base.append(f"{generic} (S T : Submodule K V) (u v : V) (r : K) : {operation}")
    for operation in [
      "f x = f y → f y = f x", "Function.Injective f → f x = f y → x = y",
      "Function.Injective f → Function.Injective g → Function.Injective (g ∘ f)",
      "Function.Surjective f → Function.Surjective g → Function.Surjective (g ∘ f)",
      "(∃ x, f x = u) → ∃ x, g (f x) = g u",
      "f x = u → ∃ y, f y = u", "u = v → (g ∘ f) x = g v ↔ f x = v",
      "x = y → g (f x) = g (f y)", "(f x = u ∧ f y = v) → f x = u",
      "t ∈ Set.range f → g t ∈ Set.range (g ∘ f)"
    ]:
        if "↔ f x = v" in operation: continue # requires injectivity; keep training statements unconditional
        base.append(f"(X Y Z : Type*) (f : X → Y) (g : Y → Z) (x y : X) (u v t : Y) : {operation}")
    for operation in [
      "a ∈ A ∩ B ↔ a ∈ B ∧ a ∈ A", "a ∈ A ∪ B ↔ a ∈ A ∨ a ∈ B",
      "A ⊆ B → B ⊆ C → A ⊆ C", "A ⊆ B → A ∩ C ⊆ B ∩ C",
      "A ∩ B = B ∩ A", "A ∪ B = B ∪ A", "A ∩ A = A", "A ∪ A = A",
      "A ⊆ A ∪ B", "A ∩ B ⊆ A", "A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C)",
      "A ⊆ B → a ∈ A → a ∈ B", "a ∈ A → a ∈ B → a ∈ A ∩ B",
      "a ∈ A ∪ B → (a ∈ A → a ∈ C) → (a ∈ B → a ∈ C) → a ∈ C"
    ]: base.append(f"(X : Type*) (A B C : Set X) (a : X) : {operation}")
    for operation in [
      "a + b = b + a", "a*b = b*a", "a*(b+c) = a*b+a*c",
      "(a+b)+c = a+(b+c)", "a+b-b = a", "a-b = -(b-a)",
      "a * 0 = 0", "(a-b)*(a+b) = a^2-b^2", "(a+b)^2 = a^2+2*a*b+b^2",
      "a = b → a+c = b+c", "a = 0 → a*b+c = c"
    ]: base.append(f"(K : Type*) [CommRing K] (a b c : K) : {operation}")
    for operation in [
      "(P ∧ Q) → (Q ∧ P)", "(P ∨ Q) → (Q ∨ P)", "P → Q → P ∧ Q",
      "(P ↔ Q) → (Q ↔ P)", "(P → Q) → (Q → R) → P → R",
      "(P ∨ Q) → (P → R) → (Q → R) → R", "(P ∧ Q) ↔ (Q ∧ P)",
      "P ∧ (Q ∨ R) ↔ (P ∧ Q) ∨ (P ∧ R)"
    ]: base.append(f"(P Q R : Prop) : {operation}")
    return base
