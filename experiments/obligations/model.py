"""Train action-conditioned latent predictors over elaborated theorem statements, not lemma IDs."""
import argparse,collections,copy,hashlib,re,time
from functools import lru_cache
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F
from graph import HERE,read,save

DIM=384
Z=48
SEEDS=(17,29,43)
BUDGETS=(1,2,4,8,16,32)
@lru_cache(maxsize=16000)
def features(s):
    words=re.findall(r"<[^>\n]+>|[\w?]+|[^\s]",s[:13000])
    count=collections.Counter(words+[a+"\t"+b for a,b in zip(words,words[1:])])
    out=torch.zeros(DIM)
    for term,n in count.items():
        k=int.from_bytes(hashlib.blake2s(term.encode(),digest_size=4).digest(),"little")
        out[k%DIM]+=(1 if k&512 else -1)*n**.5
    return F.normalize(out,dim=0)

class Predictor(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder=nn.Sequential(nn.Linear(DIM,96),nn.GELU(),nn.Linear(96,Z))
        self.lemma=nn.Sequential(nn.Linear(DIM,80),nn.GELU(),nn.Linear(80,32))
        self.step=nn.Sequential(nn.Linear(Z+32,96),nn.GELU(),nn.Linear(96,Z))
    def forward(self,s,lt):
        z=self.encoder(s)
        return z+self.step(torch.cat((z,self.lemma(lt)),-1))

def train(rows,seed):
    data=[p for r in rows for p in r["proposals"]]
    if not data:raise ValueError("no training traces")
    x=torch.stack([features(p["view"]) for p in data])
    a=torch.stack([features(p["type"]) for p in data])
    y=torch.stack([features(p["next"]) for p in data])
    torch.manual_seed(seed);m=Predictor();target=copy.deepcopy(m.encoder).requires_grad_(False)
    opt=torch.optim.AdamW(m.parameters(),lr=.0015);start=time.perf_counter()
    for _ in range(20):
        for i in torch.randperm(len(x)).split(72):
            pred=m(x[i],a[i])
            with torch.no_grad(): yt=target(y[i])
            z=m.encoder(torch.cat([x[i],y[i]]));center=z-z.mean(0)
            cov=center.T@center/(len(center)-1);v=cov.diag()
            loss=F.mse_loss(pred,yt)+F.relu(.6-(v+.0001).sqrt()).mean()+.02*(cov-torch.diag(v)).square().mean()
            opt.zero_grad(set_to_none=True);loss.backward()
            nn.utils.clip_grad_norm_(m.parameters(),5);opt.step()
            with torch.no_grad():
                for q,p in zip(target.parameters(),m.encoder.parameters(),strict=True):q.lerp_(p,.04)
    return m.eval(),dict(loss=float(loss.detach()),seconds=time.perf_counter()-start,transitions=len(data))

@torch.inference_mode()
def scores(model,row,memory):
    p=row["proposals"]
    if not p:return [],[]
    inp=torch.stack([features(x["view"]) for x in p])
    act=torch.stack([features(x["type"]) for x in p])
    pred=F.normalize(model(inp,act),dim=-1)
    target=F.normalize(model.encoder(features("<SOLVED>")),dim=0)
    terminal=pred@target
    memory_score=(pred@memory.T).max(dim=-1).values if len(memory)>0 else terminal
    return terminal.tolist(),(.75*memory_score+.25*terminal).tolist()

def measure(test,audit,ranking):
    ret=[]
    for row,order in zip(test,ranking,strict=True):
        actual=next(((i+1,j) for i,j in enumerate(order)
                     if f"{row['id']}:{j}" in audit),None)
        ret.append(dict(id=row["id"],first=list(actual) if actual else None,order=order))
    cnt=[sum(r["first"] is not None and r["first"][0]<=b for r in ret) for b in BUDGETS]
    return dict(counts=cnt,cases=ret)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("phase",choices=("train","evaluate"));ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args();torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    out=a.out;d=read(out/"train.json")
    if a.phase=="train":
        stats={}
        for s in SEEDS:
            m,info=train(d,s);torch.save(m.state_dict(),out/f"model-{s}.pt");stats[s]=info
            print(s,info,flush=True)
        save(out/"training.json",stats);return
    test=read(out/"test.json");audit=read(out/"audit.json")
    variants={}
    rotations=[]
    vocab={p["name"] for r in d for p in r["proposals"]}
    for kind in ("native-index","lexical"):
        order=[]
        for row in test:
            p=row["proposals"]
            if kind=="native-index":order.append([q["idx"] for q in p])
            else:
                def relevance(q):
                    return float(features(q["view"])@features(q["type"]))
                order.append([q["idx"] for q in sorted(p,key=lambda q:(-relevance(q),q["idx"]))])
        variants[kind]=measure(test,audit,order)
    memories=sorted({p["next"] for r in d for p in r["proposals"]
                     if p["closed"] and p["next"] not in ("<FAILED>","<SOLVED>")})
    for s in SEEDS:
        net=Predictor();net.load_state_dict(torch.load(out/f"model-{s}.pt",weights_only=True));net.eval()
        with torch.inference_mode():
            memory=F.normalize(net.encoder(torch.stack([features(c) for c in memories])),dim=-1) if memories else torch.empty(0,Z)
        orders=[[],[]]
        for row in test:
            for i,v in enumerate(scores(net,row,memory)):
                orders[i].append(sorted(range(len(v)),key=lambda j:(-v[j],j)))
        for kind,idx in (("terminal",0),("closable-neighborhood",1)):
            variants[f"{kind}-{s}"]=measure(test,audit,orders[idx])
    pool={int(k.split(":")[0]) for k in audit if "native" not in k}
    native={f"native-{i}":[r["id"] for r in test if f"{r['id']}:native{i}" in audit] for i in range(2)}
    p=[q for row in test for q in row["proposals"]]
    doc=dict(budgets=BUDGETS,training=read(out/"training.json"),
             train_roots=sum(bool(r["root"]) for r in d),memory_states=len(memories),visible=sum(bool(r["root"]) for r in test),
             test=[dict(id=r["id"],name=r["name"],sha=r["sha"],
                        proposals=[dict(idx=q["idx"],lemma=q["name"],intro=q["intro"],
                                        post_apply=q["next"]!="" and q["next"] not in ("<FAILED>","<SOLVED>"))
                                   for q in r["proposals"]]) for r in test],
             candidate_count=len(p),unseen_lemma_occurrences=sum(q["name"] not in vocab for q in p),
             audit=audit,variants=variants,native=native,full_pool=sorted(pool),
             parameters=sum(q.numel() for q in Predictor().parameters()))
    save(out/"receipt.json",doc)
    for k,d in variants.items():print(k,d["counts"])
    print("Native:",native,"pool:",sorted(pool),"training-only memory states:",len(memories))

if __name__=="__main__":main()
