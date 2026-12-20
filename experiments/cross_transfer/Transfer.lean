import Lean
open Lean Elab Tactic Meta
open Lean.Meta.LibrarySearch

macro "ct_close" : tactic =>
  `(tactic| all_goals (first | (solve_by_elim; done) | (simp_all; done) | (aesop; done)))
macro "ct_local" : tactic =>
  `(tactic| first | assumption | solve_by_elim)
macro "ct_fact" : tactic =>
  `(tactic| first
    | assumption
    | exact StrictMono.tendsto_atTop (by assumption)
    | exact UniformContinuous.continuous (by assumption)
    | exact Continuous.continuousOn (by assumption)
    | exact IsCompact.isClosed (by assumption)
    | solve_by_elim)

syntax "ct_apply " term : tactic
macro_rules
  | `(tactic| ct_apply $r:term) => `(tactic| apply $r; ct_close)

syntax "ct_local_bind " term : tactic
macro_rules
  | `(tactic| ct_local_bind $r:term) =>
    `(tactic| first
      | exact $r
      | exact $r (by ct_local)
      | exact $r (by ct_local) (by ct_local)
      | exact $r (by ct_local) (by ct_local) (by ct_local))

syntax "ct_fact_bind " term : tactic
macro_rules
  | `(tactic| ct_fact_bind $r:term) =>
    `(tactic| first
      | exact $r
      | exact $r (by ct_fact)
      | exact $r (by ct_fact) (by ct_fact)
      | exact $r (by ct_fact) (by ct_fact) (by ct_fact))

private def budget (x : TacticM α) : TacticM α :=
  withTheReader Core.Context (fun c => { c with maxHeartbeats := 60000000 }) <|
    withOptions (fun o => maxHeartbeats.set o 60000) <| withCurrHeartbeats x

private def tryT (t : TSyntax `tactic) : TacticM Bool :=
  tryCatchRuntimeEx (do
    withoutRecover <| evalTactic t
    return true) (fun _ => pure false)

private def tryApply (r : TSyntax `term) : TacticM (String × Bool) := budget do
  if !(← tryT (← `(tactic| apply $r))) then return ("rejected",false)
  if (← getGoals).isEmpty then return ("direct",true)
  let ok ← tryT (← `(tactic| ct_close))
  if ok then return ("open", (← getGoals).isEmpty)
  return ("open",false)

elab "ct_probe " tag:str : tactic => do
  let init ← saveState
  let root ← withMainContext do return (← ppExpr (← getMainTarget)).pretty
  let mut rows : Array Json := #[]
  let mut idx := 0
  for intro in [false,true] do
    init.restore
    if intro then
      let ok ← budget (tryT (← `(tactic| intros)))
      unless ok do continue
      if (← getGoals).isEmpty then continue
      let new ← withMainContext do return (← ppExpr (← getMainTarget)).pretty
      if root == new then continue
    let anchor ← saveState
    let preds ← withMainContext do libSearchFindDecls (← getMainTarget)
    let mut selected : Array Name := #[]
    for (n,m) in preds do
      if selected.size >= 16 then break
      if m == .none && !n.isInternal && !selected.contains n then selected := selected.push n
    for n in selected do
      let r ← `(term| $(mkIdent n):ident)
      let start ← IO.monoMsNow
      let (status,plain) ← tryApply r
      let dur0 := (← IO.monoMsNow)-start
      anchor.restore
      let start ← IO.monoMsNow
      let v ← budget (tryT (← `(tactic| ct_local_bind $r)))
      let localOk ← if v then (List.isEmpty <$> getGoals) else pure false
      let dur1 := (← IO.monoMsNow)-start
      anchor.restore
      let start ← IO.monoMsNow
      let v ← budget (tryT (← `(tactic| ct_fact_bind $r)))
      let factOk ← if v then (List.isEmpty <$> getGoals) else pure false
      let dur2 := (← IO.monoMsNow)-start
      anchor.restore
      rows := rows.push (Json.mkObj [("idx",toJson idx),("intro",toJson intro),("lemma",toJson n.toString),
        ("apply",toJson status),("win",toJson #[plain,localOk,factOk]),("ms",toJson #[dur0,dur1,dur2])])
      idx := idx+1
  init.restore
  logInfo m!"CT|{(Json.mkObj [("id",toJson tag.getString),("rows",toJson rows)]).compress}"
