import Lean
open Lean Elab Command
elab "mj_check " label:str d:command : command => do
  withoutModifyingEnv do
    let fullName := (← getCurrNamespace) ++ `mj_proof
    if (← getEnv).contains fullName then
      throwError "certificate from another attempt is visible"
    elabCommand d
    let ax ← collectAxioms fullName
    let allowed := [`propext, `Classical.choice, `Quot.sound]
    if ax.all (· ∈ allowed) then
      logInfo m!"MJAUDIT|{label.getString}|accepted"
    else
      logInfo m!"MJAUDIT|{label.getString}|rejected"
