"""Frozen zero-shot operation bridge: Nat-trained checkpoints, Bool and List goals."""
import argparse, hashlib, json, random, time
from collections import deque
from pathlib import Path
import torch
from .audit import blocks,lean_output
from .domain import apply,cert,from_json,moves,nodes,TIERS,tree,VARIABLES
from .run import BUDGETS,SEEDS,World,bidir,search

def available(x,family):
    actions=moves(x)
    return tuple(a for a in actions if a[1]!=0) if family=="list_append" else actions

def distances(x,depth,family):
    q=deque([x]); d={x:0}
    while q:
        s=q.popleft()
        if d[s]==depth: continue
        for a in available(s,family):
            z=apply(s,a)
            if z not in d: d[z]=d[s]+1;q.append(z)
    return d

def freeze():
    rng=random.Random(781350)
    rows=[]
    for family in ("list_append","boolean_connectives"):
        seen=set()
        for low,hi in TIERS:
            for _ in range(8):
                for k in range(1200):
                    count=5 if hi<=4 else 6
                    variables=list(VARIABLES[1:count+1]) if family=="list_append" else list(VARIABLES[:count-1]+VARIABLES[-1])
                    if family!="list_append": rng.shuffle(variables)
                    src=tree(variables,"addition" if family=="list_append" else "mixed",rng)
                    if family=="boolean_connectives" and len(set(nodes(src)))!=2: continue
                    options=[(t,d) for t,d in distances(src,hi,family).items()
                             if low<=d<=hi and (src,t) not in seen and (t,src) not in seen]
                    if options: break
                else: raise RuntimeError(f"could not generate {family} {low}–{hi}")
                dst,d=rng.choice(options);seen.add((src,dst))
                rows.append(dict(id=len(rows),family=family,tier=f"{low}-{hi}",src=src,dst=dst,distance=d))
    return rows

def localized_certificate(i,x,y,plan,family):
    code=cert(i,x,y,plan)
    if family=="list_append":
        return code.replace(": Nat",": List Nat").replace(" + "," ++ ").replace("Nat.add_assoc","List.append_assoc")
    return (code.replace(": Nat",": Bool").replace(" + "," || ").replace(" * "," && ")
            .replace("Nat.add_","Bool.or_").replace("Nat.mul_","Bool.and_"))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("freeze","run"))
    p.add_argument("--holdout",type=Path,required=True)
    p.add_argument("--lean");p.add_argument("--checkpoints",type=Path);p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.mode=="freeze":
        with a.holdout.open("x") as f: f.write(json.dumps(freeze(),separators=(",",":"))+"\n")
        return
    if not (a.lean and a.checkpoints and a.out): p.error("run requires Lean, checkpoints, and output")
    raw=a.holdout.read_bytes()
    assert raw==(json.dumps(freeze(),separators=(",",":"))+"\n").encode(),"holdout differs from lock"
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    a.out.mkdir(parents=True,exist_ok=True)
    rows=json.loads(raw);results=[]
    arms=[("fixed",None),("bidir",None)]+[(k,s) for s in SEEDS for k in ("one","multi","rollout","progress")]
    for kind,s in arms:
        model=None
        if s is not None:
            model=World()
            model.load_state_dict(torch.load(a.checkpoints/f"{'multi' if kind=='rollout' else kind}-{s}.pt",weights_only=True,map_location="cpu"))
            model.eval()
        lines=[];rec=[]
        apply.cache_clear()
        started=time.perf_counter()
        for r in rows:
            x,y=map(from_json,(r["src"],r["dst"]))
            family=r["family"]; mask=lambda x: available(x,family)
            if kind=="bidir": plan,n=bidir(x,y,128,action_space=mask)
            else: plan,n=search(x,y,model,128,roll=(kind=="rollout"),action_space=mask)
            if plan: lines.append(localized_certificate(r["id"],x,y,plan,family))
            rec.append(dict(id=r["id"],used=n,plan=plan,family=family,tier=r["tier"]))
        elapsed=time.perf_counter()-started
        proof=blocks(lines)
        if lines:
            for _ in range(2): lean_output(a.lean,proof,len(lines))
            (a.out/f"{kind}-{s}.lean").write_text(proof)
        results.append(dict(arm=kind,seed=s,seconds=elapsed,proof_count=len(lines),rows=rec,
                            certificate_sha256=hashlib.sha256(proof.encode()).hexdigest()))
        print(kind,s,len(lines),flush=True)
    (a.out/"transfer.json").write_text(json.dumps(dict(holdout_sha256=hashlib.sha256(raw).hexdigest(),
        budgets=BUDGETS,results=results),separators=(",",":"))+"\n")

if __name__=="__main__": main()
