"""Lookup-only diagnosis for the native-only Munkres control hit."""
import argparse
from pathlib import Path
from run import cases,IMPORTS,run_lean
p=argparse.ArgumentParser()
p.add_argument("--mathlib",type=Path,required=True);p.add_argument("--proofnet",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
c=next(c for c in cases(a.proofnet) if c["id"]==113)
probe="""\nopen Lean Elab Tactic Meta
open Lean.Meta.LibrarySearch
elab "dj_inspect_min" : tactic => withMainContext do
  let c ← libSearchFindDecls (← getMainTarget)
  let star ← getStarLemmas
  let needle := `Continuous.min
  logInfo m!"flat: {c.size}; first: {c.toList.idxOf? (needle,.none)}; star: {star.toList.idxOf? (needle,.none)}"
  let symm ← librarySearchSymm libSearchFindDecls (← getMainGoal)
  let names := symm.toList.map (·.2)
  logInfo m!"symmetry-aware: {names.length}; first: {names.idxOf? (needle,.none)}"
"""
impl=(Path(__file__).parent/"Directions.lean").read_text().removeprefix("import Lean\n")
prefix=IMPORTS+impl+probe+c["opening"]+"\n"+c["helper"]
src=prefix+"\nexample "+c["statement"]+" := by\n  classical\n  try intros\n  dj_inspect_min\n  sorry\n"
src+="\ntheorem native_only_candidate "+c["statement"]+" := by\n  classical\n  try intros\n  dj_apply Continuous.min 0 0\n  dj_close\n\n#print axioms native_only_candidate\n"
rc,log=run_lean(a.mathlib,src,a.out/"diagnostic-113.log")
if rc:raise RuntimeError(log)
print(log)
