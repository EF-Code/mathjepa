import Lean
open Lean Elab Tactic Meta
open Lean.Meta.LibrarySearch

def djMode (m : DeclMod) : Nat := match m with
  | .none => 0 | .mp => 1 | .mpr => 2

def djDecode (m : Nat) : DeclMod :=
  if m == 1 then .mp else if m == 2 then .mpr else .none

def djApply (n : Name) (m : DeclMod) (defer : Bool) : TacticM Unit := withMainContext do
  let g ← getMainGoal
  let e ← mkLibrarySearchLemma n m
  let gs ← g.apply e {allowSynthFailures := defer}
  replaceMainGoal gs

syntax "dj_apply " ident num num : tactic
elab_rules : tactic
  | `(tactic| dj_apply $n:ident $dir:num $mode:num) => do
    if dir.getNat > 2 || mode.getNat > 1 then throwError "bad candidate selector"
    djApply n.getId (djDecode dir.getNat) (mode.getNat == 1)

macro "dj_close" : tactic =>
  `(tactic| all_goals (first | (assumption; done) | (solve_by_elim; done) | (simp_all; done)))

private def djBudget (n : Nat) (a : TacticM α) : TacticM α :=
  withTheReader Core.Context (fun q => {q with maxHeartbeats := 1000*n}) <|
    withOptions (fun o => maxHeartbeats.set o n) <| withCurrHeartbeats a

private def djStatus (x : TacticM Unit) : TacticM String :=
  tryCatchRuntimeEx (do withoutRecover x; return "ok")
    (fun ex => pure (if ex.isMaxHeartbeat then "timeout" else "rejected"))

private def djTrial (n : Name) (mod : DeclMod) (defer : Bool) : TacticM Json := djBudget 30000 do
  let t ← IO.monoMsNow
  let s ← djStatus (djApply n mod defer)
  let t1 ← IO.monoMsNow
  let gs ← if s == "ok" then getGoals else pure []
  let mut classes := 0
  for g in gs do
    let isCl ← g.withContext do isClass? (← instantiateMVars (← g.getType))
    if isCl.isSome then classes := classes + 1
  let close ← if s != "ok" then pure "not-run"
              else if gs.isEmpty then pure "direct"
              else djStatus (evalTactic (← `(tactic| dj_close)))
  let t2 ← IO.monoMsNow
  let solved := (close == "direct") || (close == "ok" && (← getGoals).isEmpty)
  return Json.mkObj [("apply",toJson s),("close",toJson close),("classGoals",toJson classes),
    ("otherGoals",toJson (gs.length-classes)),("solved",toJson solved),
    ("applyMs",toJson (t1-t)),("closeMs",toJson (t2-t1))]

elab "dj_probe " label:str : tactic => do
  let initial ← saveState
  let _ ← djBudget 30000 (djStatus (evalTactic (← `(tactic| try intros))))
  let anchor ← saveState
  let start ← IO.monoMsNow
  let all ← withMainContext do libSearchFindDecls (← getMainTarget)
  let queryMs := (← IO.monoMsNow)-start
  let mut raw : Array (Name × DeclMod) := #[]
  let mut full : Array (Name × DeclMod) := #[]
  for (n,m) in all do
    if n.isInternal then continue
    if full.size < 12 && !full.contains (n,m) then full := full.push (n,m)
    if m == .none && raw.size < 12 && !raw.contains (n,m) then raw := raw.push (n,m)
    if raw.size >= 12 && full.size >= 12 then break
  let union := raw ++ full.filter (fun x => !raw.contains x)
  let mut rows := #[]
  for (n,m) in union do
    anchor.restore
    let strict ← djTrial n m false
    anchor.restore
    let deferred ← djTrial n m true
    rows := rows.push (Json.mkObj [("name",toJson n.toString),("direction",toJson (djMode m)),
      ("rawRank",toJson (raw.toList.idxOf? (n,m))),("fullRank",toJson (full.toList.idxOf? (n,m))),
      ("strict",strict),("deferred",deferred)])
  anchor.restore
  let nativeStatus ← djBudget 360000 (djStatus (evalTactic (← `(tactic| exact?))))
  let native := nativeStatus == "ok" && (← getGoals).isEmpty
  initial.restore
  logInfo m!"DJ|{(Json.mkObj [("id",toJson label.getString),("lookupMs",toJson queryMs),
      ("native",toJson native),("nativeStatus",toJson nativeStatus),("rows",toJson rows)]).compress}"
