import Lean
open Lean Elab Command
elab "mj_check " label:str d:command : command => do
  withoutModifyingEnv do
    if (← getEnv).contains `mj_proof then
      throwError "audit environment already contains mj_proof"
    elabCommand d
    let axioms ← collectAxioms `mj_proof
    let allowed := [`propext, `Classical.choice, `Quot.sound]
    if !axioms.all (· ∈ allowed) then
      logInfo m!"MJAUDIT|{label.getString}|rejected"
    else
      logInfo m!"MJAUDIT|{label.getString}|accepted"
