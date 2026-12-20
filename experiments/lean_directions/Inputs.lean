namespace DirectionFixture

inductive Antecedent : Prop where
  | make : Antecedent

inductive Consequent : Prop where
  | make : Consequent

theorem relation : Antecedent ↔ Consequent :=
  ⟨fun _ => Consequent.make, fun _ => Antecedent.make⟩

class Marker (α : Type) where
  token : True

inductive Result (α : Type) : Prop where
  | make : True → Result α

theorem viaMarker (α : Type) [Marker α] : Result α :=
  Result.make (Marker.token α)

theorem coupled (α : Type) [Marker α] : Antecedent ↔ Result α :=
  ⟨fun _ => viaMarker α, fun _ => Antecedent.make⟩

end DirectionFixture
