"""Independently rerun accepted textbook proofs without a model or trace."""
import argparse, concurrent.futures, json
from pathlib import Path
try:
    from .run import benchmark,verify_one,git,HERE
except ImportError:
    from run import benchmark,verify_one,git,HERE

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
    def one(c):
        v,h=verify_one(a.mathlib,held[c["id"]],c["action"],lock["per_trial_heartbeats"],a.out)
        if v!="accepted" or h!=c["proof_sha256"]:
            raise ValueError(f"proof did not replay: {c['id']} / {c['action']}")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool: list(pool.map(one,ok))
    print(f"Independently verified {len(ok)} exact certificate(s) on {len({c['id'] for c in ok})} goals.")

if __name__=="__main__": main()
