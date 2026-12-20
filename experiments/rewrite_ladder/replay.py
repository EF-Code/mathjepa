"""Replay compact receipts without retraining. Leap from paths to exact Lean proofs."""
import argparse, hashlib, json, subprocess
from pathlib import Path
from .audit import blocks,lean_output
from .domain import cert,from_json
from .transfer import localized_certificate

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lean",required=True)
    p.add_argument("--data",type=Path,default=Path(__file__).parent)
    a=p.parse_args()
    if "version 4.34.0," not in subprocess.check_output([a.lean,"--version"],text=True):
        raise ValueError("exact Lean version required")
    for suite,hold in (("nat","holdout.json"),("transfer","transfer-holdout.json")):
        raw=(a.data/hold).read_bytes()
        goals={r["id"]:r for r in json.loads(raw)}
        data=json.loads((a.data/f"{suite}-results.json").read_bytes())
        if hashlib.sha256(raw).hexdigest()!=data["holdout_sha256"]: raise ValueError("wrong holdout")
        total=0
        for arm in data["results"]:
            lines=[]
            rows=arm["rows"]
            if {x[0] for x in rows}!=set(goals) or len(rows)!=len(goals):
                raise ValueError("missing or duplicate goal")
            for i,used,plan in rows:
                if not 0<=used<=max(data["budgets"]) or (plan is not None and not 0<len(plan)<=used):
                    raise ValueError("invalid application count")
                if plan is None: continue
                goal=goals[i]; x,y=map(from_json,(goal["src"],goal["dst"]))
                if suite=="transfer": lines.append(localized_certificate(i,x,y,plan,goal["family"]))
                else: lines.append(cert(i,x,y,plan))
            source=blocks(lines)
            if hashlib.sha256(source.encode()).hexdigest()!=arm["certificate_sha256"]:
                raise ValueError("proof hash mismatch")
            if len(lines)!=arm["proof_count"]: raise ValueError("proof count mismatch")
            if lines: lean_output(a.lean,source,len(lines))
            total+=len(lines)
        print(f"{suite}: rechecked {total} arm/goal proofs",flush=True)

if __name__=="__main__": main()
