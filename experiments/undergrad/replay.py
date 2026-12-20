"""Independently rerun accepted textbook proofs without a model or trace."""
import argparse, json
from pathlib import Path
try:
    from .run import benchmark,git,HERE,run_lean,IMPORTS,ACTIONS
    from .batch import batch
except ImportError:
    from run import benchmark,git,HERE,run_lean,IMPORTS,ACTIONS
    from batch import batch

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--mathlib",type=Path,required=True)
    p.add_argument("--proofnet",type=Path,required=True)
    p.add_argument("--receipt",type=Path,default=HERE/"results.json")
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    lock=json.loads((HERE/"lock.json").read_text())
    if git(a.mathlib)!=lock["mathlib"]: raise ValueError("wrong Mathlib")
    r=json.loads(a.receipt.read_text())
    held={c["id"]:c for c in benchmark(a.proofnet,lock)}
    assert set(held)=={c["id"] for c in r["holdout"]}
    assert all(held[c["id"]]["statement_sha256"]==c["statement_sha256"] for c in r["holdout"])
    ok=[c for c in r["candidate_results"] if c["status"]=="accepted"]
    jobs=[(held[c["id"]],c["action"],ACTIONS[c["action"]]) for c in ok]
    got=batch(a.mathlib,jobs,lock["per_trial_heartbeats"],a.out,run_lean,IMPORTS)
    expected={(c["id"],c["action"]):("accepted",c["proof_sha256"]) for c in ok}
    if got!=expected: raise ValueError("independent replay mismatch")
    print(f"Independently verified {len(ok)} exact certificate(s) on {len({c['id'] for c in ok})} goals.")

if __name__=="__main__": main()
