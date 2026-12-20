"""Exploratory held-out action sensitivity, only on differing nonfailed outcomes."""
import itertools,json
from pathlib import Path
import torch
from torch.nn import functional as F
from model import World,collate
from graph import load,put

def trial(out):
    models=load(out/"models.json"); test=load(out/"test.json"); checked=load(out/"audited.json")
    pairs=[]
    for row in test:
        root=row["root"]
        if not root:continue
        roots={e["a"]:e["next"] for e in row["edges"] if e["p"]==-1}
        by={}
        for e in row["edges"]:
            p,a,t=e["p"],e["a"],e["next"]
            if t=="<FAILED>" or (t=="<SOLVED>" and f"{row['id']}:{p+1}:{a}" not in checked):continue
            by.setdefault(p,[]).append((a,t))
        for p,ee in by.items():
            st=root if p<0 else roots[p]
            for (a,t),(b,u) in itertools.permutations(ee,2):
                if t!=u:pairs.append((row["id"],st,a,b,t))
    if not pairs:return dict(pairs=0,wins={})
    with torch.inference_mode():
        x,m=collate([s for _,s,_,_,_ in pairs]); y,n=collate([t for _,_,_,_,t in pairs])
        a=torch.tensor([a for _,_,a,_,_ in pairs]);b=torch.tensor([b for _,_,_,b,_ in pairs])
        r={}
        for k in models:
            model=World(k.startswith("attention")).eval()
            model.load_state_dict(torch.load(out/f"{k}.pt",weights_only=True))
            _,z=model.encoder(x,m);_,target=model.encoder(y,n)
            d=(model.step(z,b)-target).square().mean(1)-(model.step(z,a)-target).square().mean(1)
            r[k]=dict(wins=int((d>1e-7).sum()),ties=int((d.abs()<=1e-7).sum()))
    return dict(pairs=len(pairs),goals=len({i for i,*_ in pairs}),wins=r)

if __name__=="__main__":
    import sys
    torch.set_num_threads(1)
    out=Path(sys.argv[1])
    result=trial(out)
    put(out/"action-probe.json",result)
    print(json.dumps(result))
