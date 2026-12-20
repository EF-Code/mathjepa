import Lean
open Lean Elab Tactic Meta
open Lean.Meta.LibrarySearch

private def stateView : TacticM String := do
  let mut out := #[]
  for g in (← getGoals) do
    let s ← g.withContext do
      let mut lines := #[]
      for d in (← getLCtx) do
        unless d.isImplementationDetail do
          lines := lines.push (← ppExpr (← instantiateMVars d.type)).pretty
      return String.intercalate "\n" (lines.toList ++ ["⊢ " ++ (← ppExpr (← instantiateMVars (← g.getType))).pretty])
    out := out.push s
  return String.intercalate "\n<GOAL>\n" out.toList

private def act (t : TSyntax `tactic) (limit : Nat := 48000) : TacticM Bool := do
  tryCatchRuntimeEx (do
    withTheReader Core.Context (fun c => { c with maxHeartbeats := limit * 1000 }) <|
      withOptions (fun opt => maxHeartbeats.set opt limit) <| withCurrHeartbeats <| withoutRecover <| evalTactic t
    return true) (fun _ => pure false)

private def traceOne (anchor : Tactic.SavedState) (name : Name) (view : String)
    (intro : Bool) (idx : Nat) : TacticM Json := do
  anchor.restore
  let ty ← withMainContext do
    return (← ppExpr (← getConstInfo name).type).pretty
  let changed ← act (← `(tactic| apply $(mkIdent name):ident))
  let mut result := "<FAILED>"
  let mut closed := false
  if changed then
    if (← getGoals).isEmpty then
      result := "<SOLVED>"
      closed := true
    else
      result ← stateView
      let close ← `(tactic| all_goals (first | (solve_by_elim; done) | (simp_all; done) | (aesop; done)))
      if (← act close) then closed := (← getGoals).isEmpty
  return Json.mkObj [("idx",toJson idx),("intro",toJson intro),("name",toJson name.toString),
    ("type",toJson ty),("view",toJson view),("next",toJson result),("closed",toJson closed)]

elab "mj_premises " label:str : tactic => do
  let initial ← saveState
  let root ← stateView
  let mut results := #[]
  let mut native := #[]
  let nativeTactics := #[(← `(tactic| exact?)), (← `(tactic| aesop))]
  for i in [:nativeTactics.size] do
    initial.restore
    if (← act nativeTactics[i]! 80000) then
      if (← getGoals).isEmpty then native := native.push i
  for isIntro in [false,true] do
    initial.restore
    if isIntro then
      let did ← act (← `(tactic| intros))
      unless did do continue
      if (← getGoals).isEmpty then continue
    let view ← stateView
    if isIntro && view == root then continue
    let anchor ← saveState
    let proposals ← withMainContext do libSearchFindDecls (← getMainTarget)
    let mut selected : Array Name := #[]
    for (name, modifier) in proposals do
      if selected.size >= 16 then break
      if name.isInternal || selected.contains name then continue
      if modifier == .none then selected := selected.push name
    for n in selected do
      results := results.push (← traceOne anchor n view isIntro results.size)
  initial.restore
  logInfo m!"MJP|{(Json.mkObj [("id",toJson label.getString),("root",toJson root),("native",toJson native),("proposals",toJson results)]).compress}"
