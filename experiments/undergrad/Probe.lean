import Lean
open Lean Elab Tactic Meta

private def mjSnapshot : TacticM String := do
  let gs ← getGoals
  let mut out := #[]
  for g in gs do
    let rendered ← g.withContext do
      let ctx ← getLCtx
      let mut parts := #[]
      for d in ctx do
        unless d.isImplementationDetail do
          parts := parts.push (← ppExpr d.type).pretty
      let t := (← ppExpr (← g.getType)).pretty
      return String.intercalate "\n" (parts.toList ++ ["⊢ " ++ t])
    out := out.push rendered
  return String.intercalate "\n<GOAL>\n" out.toList

elab "mj_trial " label:str " => " ts:tacticSeq : tactic => do
  let root ← mjSnapshot
  let saved ← saveState
  let start ← IO.monoMsNow
  let mut success := false
  let mut result := "<FAILED>"
  try
    withoutRecover <| evalTactic ts
    if (← getGoals).isEmpty then
      success := true
      result := "<SOLVED>"
    else
      result ← mjSnapshot
  catch _ =>
    pure ()
  let elapsed ← IO.monoMsNow
  saved.restore
  let obj := Json.mkObj [
    ("label", toJson label.getString), ("root", toJson root),
    ("next", toJson result), ("solved", toJson success),
    ("ms", toJson (elapsed - start))]
  logInfo m!"MJ|{obj.compress}"
