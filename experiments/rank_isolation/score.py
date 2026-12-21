"""Generate blind ranks and evaluate them only against twice-replayed Lean scripts."""
import argparse, collections, hashlib, json, math, random, re, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"obligations"))
import model
import torch

B=(1,2,4,8,16,32,96)

def terms(s):
    return re.findall(r"[A-Za-z][\w'.]*|[·+*×≤≥↔→⁻∪∩∧∨¬∈⊆𝓝]",s)

def tail(s):
    # Ignore return arrows inside parenthesized premises. The Lean index
    # already compares parsed expression heads; this adds weighted text.
    start=0;depth=0
    for i,c in enumerate(s):
        if c in "([{": depth+=1
        if c in ")]}": depth=max(0,depth-1)
        if depth==0 and c in "→,": start=i+1
    return s[start:]

def fixed(row):
    p=row["proposals"]
    f=collections.Counter(t for q in p for t in set(terms(q["type"])))
    def v(s):
        return {t:(1+math.log((len(p)+1)/(f[t]+1))) * math.sqrt(n)
                for t,n in collections.Counter(terms(s)).items() if len(t)>1 or not t.isascii()}
    def cosine(a,b):
        den=math.sqrt(sum(x*x for x in a.values())*sum(x*x for x in b.values()))
        return sum(a[t]*b[t] for t in sorted(a.keys()&b.keys()))/den if den else 0.
    def relevant(q):
        context,_,goal=q["view"].rpartition("⊢")
        return .75*cosine(v(goal),v(tail(q["type"]))) + .25*cosine(v(context+" "+goal),v(q["type"]))
    def idx(x): return x["idx"]
    index=[idx(q) for q in sorted(p,key=lambda q:(sum(x["intro"]==q["intro"] for x in p[:idx(q)]),q["intro"]))]
    lex=[idx(q) for q in sorted(p,key=lambda q:(-relevant(q),q["idx"]))]
    ri={j:i for i,j in enumerate(index,1)}
    rl={j:i for i,j in enumerate(lex,1)}
    rrf=sorted(index,key=lambda j:(-1/(8+ri[j])-1/(8+rl[j]),ri[j]))
    return {"rrf":rrf,"index":index,"typed-lexical":lex}

def make_ranks(out):
    model_data=model.read(out/"train.json")
    blind=model.read(out/"blind.json")
    assert not any("next" in q or "closed" in q for r in blind for q in r["proposals"])
    learned={}
    mem=sorted({p["next"] for r in model_data for p in r["proposals"] if p["closed"] and p["next"] not in ("<FAILED>","<SOLVED>")})
    for s in model.SEEDS:
        net=model.Predictor()
        net.load_state_dict(torch.load(out/f"model-{s}.pt",weights_only=True))
        net.eval()
        with torch.inference_mode():
            memory=model.F.normalize(net.encoder(torch.stack([model.features(c) for c in mem])),dim=-1)
        learned[s]=(net,memory)
    rows=[]
    for r in blind:
        as_is=fixed(r)
        for s,(net,memory) in learned.items():
            term,near=model.scores(net,r,memory)
            n=len(near)
            for name,a in (("terminal",term),("jepa",near)):
                as_is[f"{name}-{s}"]=sorted(range(n),key=lambda j:(-a[j],j))
            shuffled=list(range(n));random.Random(2718*int(r["id"])+s).shuffle(shuffled)
            as_is[f"shuffle-{s}"]=[shuffled[j] for j in as_is[f"jepa-{s}"]]
        assert all(sorted(v)==list(range(len(r["proposals"]))) for v in as_is.values())
        rows.append({k:r[k] for k in ("id","name","family","sha")} | {
            "visible":bool(r["root"]),"pool_size":len(r["proposals"]),"order":as_is})
    model.save(out/"ranks.json",rows)

def compare(out):
    audit=model.read(out/"audit.json")
    ranks=model.read(out/"ranks.json")
    keys=list(ranks[0]["order"])
    panels={}
    records={}
    for panel in ("Munkres","controls"):
        rows=[r for r in ranks if (r["family"]=="Munkres")== (panel=="Munkres")]
        first={k:{} for k in keys}
        wrappers={}
        for r in rows:
            i=str(r["id"])
            verified={j for j in range(r["pool_size"]) if f"{i}:{j}" in audit}
            if verified:
                wrappers[i]=r["family"]
            for k in keys:
                first[k][i]=next((a for a,j in enumerate(r["order"][k],1) if j in verified),None)
            records[i]={k:v for k,v in r.items() if k!="order"} | dict(candidates=sorted(verified),first={k:first[k][i] for k in keys})
        eligible=len(wrappers)>=(8 if panel=="Munkres" else 15) and (panel=="Munkres" or len(set(wrappers.values()))>=3)
        counts={k:[sum(x is not None and x<=b for x in v.values()) for b in B] for k,v in first.items()}
        strong=max(("rrf","index","typed-lexical"),key=lambda k:counts[k][2])
        paired={}
        for k in keys:
            a={i for i,v in first[k].items() if v is not None and v<=4}
            b={i for i,v in first[strong].items() if v is not None and v<=4}
            wins,losses=sorted(a-b),sorted(b-a)
            n=len(wins)+len(losses)
            p=min(1.,2*sum(math.comb(n,i) for i in range(min(len(wins),len(losses))+1))/2**n)
            paired[k]=dict(wins=wins,losses=losses,exact_mcnemar_p=p)
        passing=[k for k in keys if k.startswith("jepa-") and counts[k][2]>=counts[strong][2]+3 and counts[k][3]>=counts["rrf"][3]]
        panels[panel]=dict(goals=len(rows),visible=sum(r["visible"] for r in rows),audited_coverage=wrappers,
                           enough_coverage=eligible,witnesses=sum(len(records[str(r["id"])]["candidates"]) for r in rows),
                           attempts=sum(r["pool_size"] for r in rows),counts=counts,strongest_symbolic_at_4=strong,
                           paired_at_4=paired,passing_jepa_seeds=passing,pass_gate=eligible and len(passing)>=2,
                           native=[r["id"] for r in rows if f"{r['id']}:native0" in audit])
    doc=dict(budgets=B,audit=audit,ranks_sha256=hashlib.sha256((out/"ranks.json").read_bytes()).hexdigest(),
             weights_sha256={str(s):hashlib.sha256((out/f"model-{s}.pt").read_bytes()).hexdigest() for s in model.SEEDS},
             training=model.read(out/"training.json"),panels=panels,records=records)
    model.save(out/"receipt.json",doc)
    for k,p in panels.items(): print(k,json.dumps({k:v for k,v in p.items() if k!="paired_at_4"}),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument("phase",choices=("ranks","compare"));p.add_argument("--out",required=True,type=Path);a=p.parse_args()
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    (make_ranks if a.phase=="ranks" else compare)(a.out)

if __name__=="__main__": main()
