import Lean
open Lean Elab Tactic Meta

private def stateText : TacticM String := do
  let gs ← getGoals
  let mut out := #[]
  for g in gs do
    let p ← g.withContext do
      let mut lines := #[]
      for d in (← getLCtx) do
        unless d.isImplementationDetail do
          lines := lines.push (← ppExpr d.type).pretty
      return String.intercalate "\n" (lines.toList ++ ["⊢ " ++ (← ppExpr (← g.getType)).pretty])
    out := out.push p
  return String.intercalate "\n<GOAL>\n" out.toList

private def tryStep (saved : Tactic.SavedState) (t : TSyntax `tactic) : TacticM (String × Option Tactic.SavedState) := do
  saved.restore
  try
    withTheReader Core.Context (fun ctx => { ctx with maxHeartbeats := 40000000 }) <|
      withOptions (fun opt => maxHeartbeats.set opt 40000) <| withCurrHeartbeats <| withoutRecover <| evalTactic t
    if (← getGoals).isEmpty then
      return ("<SOLVED>", none)
    return (← stateText, some (← saveState))
  catch _ =>
    return ("<FAILED>", none)

elab "mj_tree " label:str : tactic => do
  let start ← saveState
  let root ← stateText
  let code : Array (TSyntax `tactic) := #[(← `(tactic| intro)), (← `(tactic| constructor)), (← `(tactic| ext)),
             (← `(tactic| symm)), (← `(tactic| all_goals aesop)), (← `(tactic| all_goals simp_all)),
             (← `(tactic| all_goals exact?)), (← `(tactic| all_goals solve_by_elim)), (← `(tactic| all_goals assumption)),
             (← `(tactic| all_goals linarith)), (← `(tactic| all_goals ring))]
  let mut result : Array Json := #[]
  for a in [:code.size] do
    let (s, pending) ← tryStep start code[a]!
    result := result.push (Json.mkObj [("p", toJson (-1 : Int)), ("a", toJson a), ("next", toJson s)])
    if a < 4 && s != root then
      if let some before := pending then
        for b in [4:code.size] do
          let (e, _) ← tryStep before code[b]!
          result := result.push (Json.mkObj [("p", toJson a), ("a", toJson b), ("next", toJson e)])
  start.restore
  logInfo m!"MJF|{(Json.mkObj [("id", toJson label.getString), ("root", toJson root), ("edges", toJson result)]).compress}"
