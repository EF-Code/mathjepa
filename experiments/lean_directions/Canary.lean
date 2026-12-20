import Lean
import Inputs
import Directions
open Lean Elab Tactic Meta
open Lean.Meta.LibrarySearch DirectionFixture

elab "verify_indexed_as " n:num : tactic =>
  withMainContext do
    let all ← libSearchFindDecls (← getMainTarget)
    if !all.contains (``DirectionFixture.relation,djDecode n.getNat) then
      throwError "required iff orientation was not in the imported index"

theorem direction_forward (h : Antecedent) : Consequent := by
  verify_indexed_as 1
  fail_if_success dj_apply DirectionFixture.relation 0 0
  fail_if_success dj_apply DirectionFixture.relation 2 0
  dj_apply DirectionFixture.relation 1 0
  exact h

theorem direction_backward (h : Consequent) : Antecedent := by
  verify_indexed_as 2
  fail_if_success dj_apply DirectionFixture.relation 1 0
  dj_apply DirectionFixture.relation 2 0
  exact h

theorem deferred_fixture (α : Type) (h : Nonempty (Marker α)) : Result α := by
  fail_if_success dj_apply DirectionFixture.viaMarker 0 0
  dj_apply DirectionFixture.viaMarker 0 1
  exact Classical.choice h

theorem interaction_fixture (α : Type) (ha : Antecedent)
    (hm : Nonempty (Marker α)) : Result α := by
  fail_if_success dj_apply DirectionFixture.coupled 0 0
  fail_if_success dj_apply DirectionFixture.coupled 0 1
  fail_if_success dj_apply DirectionFixture.coupled 1 0
  dj_apply DirectionFixture.coupled 1 1
  all_goals (first | exact ha | exact Classical.choice hm)

#print axioms interaction_fixture
#print axioms direction_forward
#print axioms direction_backward
#print axioms deferred_fixture
