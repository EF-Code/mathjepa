"""Paired encoder/regularizer ablations; prospective action ranking over real Lean traces."""
import argparse,collections,copy,hashlib,heapq,itertools,re,time
from functools import lru_cache
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F
from graph import ACTIONS, HERE,load,put
N=len(ACTIONS)
D=96
L=16
H=48
EPOCHS=12

@lru_cache(maxsize=10000)
def vector(s):
    w=re.findall(r"<[^>]+>|[\w.'?]+|[^\s]",s)
    c=collections.Counter(w+[a+"\t"+b for a,b in zip(w,w[1:])])
    out=torch.zeros(D)
    for t,v in c.items():
        x=int.from_bytes(hashlib.blake2s(t.encode(),digest_size=4).digest(),"little")
        out[x%D]+=(1 if x&256 else -1)*v**.5
    return F.normalize(out,dim=0)

@lru_cache(maxsize=10000)
def split(s):
    # Preserve the conclusion even when a context has more than 15 clauses.
    parts=s.splitlines()
    goals=[x for x in parts if x.lstrip().startswith("⊢")]
    others=[x for x in parts if not x.lstrip().startswith("⊢")]
    selected=(goals+others)[:L] or ["<EMPTY>"]
    x=torch.zeros(L,D)
    mask=torch.zeros(L,dtype=torch.bool)
    for i,t in enumerate(selected):x[i]=vector(t);mask[i]=True
    return x,mask

def collate(strings):
    xs,ms=zip(*(split(s) for s in strings))
    return torch.stack(xs),torch.stack(ms)

class Encoder(nn.Module):
    def __init__(self,attention):
        super().__init__();self.attention=attention
        self.lin=nn.Linear(D,H)
        self.pos=nn.Embedding(L,H)
        if attention:
            self.mix=nn.MultiheadAttention(H,4,batch_first=True)
        else:
            self.mix=nn.Sequential(nn.Linear(H,2*H),nn.GELU(),nn.Linear(2*H,H))
        self.norm=nn.LayerNorm(H)
        self.proj=nn.Sequential(nn.Linear(H,H),nn.GELU(),nn.Linear(H,H))
    def forward(self,x,mask):
        v=self.lin(x)+self.pos.weight[None,:,:]
        update=self.mix(v,v,v,key_padding_mask=~mask,need_weights=False)[0] if self.attention else self.mix(v)
        v=self.norm(v+update)
        h=(v*mask[:,:,None]).sum(1)/mask.sum(1,keepdim=True)
        return h,self.proj(h)

class World(nn.Module):
    def __init__(self,attention):
        super().__init__()
        self.encoder=Encoder(attention)
        self.action=nn.Embedding(N,20)
        self.predict=nn.Sequential(nn.Linear(H+20,72),nn.GELU(),nn.Linear(72,H))
    def step(self,z,a):
        return z+self.predict(torch.cat([z,self.action(a)],-1))

def edges(rows):
    for g in rows:
        if not g["root"]:continue
        states={e["a"]:e["next"] for e in g["edges"] if e["p"]<0}
        for e in g["edges"]:
            p,a,t=e["p"],e["a"],e["next"]
            yield (g["root"] if p<0 else states[p],a,t)

def train(rows,attention,adaptive,seed):
    torch.manual_seed(seed)
    model=World(attention);ema=copy.deepcopy(model.encoder).requires_grad_(False)
    data=list(edges(rows)); strings=sorted({v for s,_,t in data for v in (s,t)})
    ids={s:i for i,s in enumerate(strings)}
    x,m=collate(strings)
    ix=torch.tensor([[ids[s],a,ids[t]] for s,a,t in data])
    opt=torch.optim.AdamW(model.parameters(),lr=.001)
    start=time.perf_counter();fires=total=0
    for _ in range(EPOCHS):
        for batch in torch.randperm(len(ix)).split(96):
            u,a,v=ix[batch].T
            ids_pair=torch.cat((u,v))
            h,z=model.encoder(x[ids_pair],m[ids_pair])
            with torch.no_grad():_,tar=ema(x[v],m[v])
            y=model.step(z[:len(u)],a)
            zc=z-z.mean(0)
            cov=zc.T@zc/(len(zc)-1);var=cov.diag()
            loss=F.mse_loss(y,tar)+F.relu(.6-(var+.0001).sqrt()).mean()+.01*(cov-torch.diag(var)).square().mean()
            if adaptive:
                def spread(w):
                    return (w-w.mean(0)).square().mean()/(w.square().mean()+.0001)
                deficit=F.relu(spread(z.detach())-spread(h));loss=loss+deficit.square()
                fires+=int(deficit.detach()>0);total+=1
            opt.zero_grad(set_to_none=True);loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(),4);opt.step()
            with torch.no_grad():
                for q,p in zip(ema.parameters(),model.encoder.parameters(),strict=True):q.lerp_(p,.04)
    return model.eval(),dict(seconds=time.perf_counter()-start,loss=float(loss.detach()),
                             upstream_gate_on=fires,upstream_gate_total=total,
                             parameters=sum(p.numel() for p in model.parameters()))

@torch.inference_mode()
def modelscores(model,text,root,compose):
    x,m=collate([text,"<SOLVED>"])
    _,z=model.encoder(x,m); goal=z[1:2]
    pred=model.step(z[0].expand(N,-1),torch.arange(N))
    score=(.5+.5*F.cosine_similarity(pred,goal)).tolist()
    if root and compose:
        par=pred[:4].repeat_interleave(N-4,dim=0)
        a=torch.arange(4,N).repeat(4)
        roll=(.5+.5*F.cosine_similarity(model.step(par,a),goal)).reshape(4,-1).max(1).values.tolist()
        for i,v in enumerate(roll):score[i]=max(score[i],v-.04)
    return score

class Control:
    def __init__(self,train):
        self.train=[g for g in train if g["root"]]
        self.root_vec=torch.stack([vector(g["root"]) for g in self.train])
        self.label=torch.zeros(len(self.train),N)
        self.comp=torch.zeros_like(self.label)
        self.by_p={}
        for j,g in enumerate(self.train):
            d={(e["p"],e["a"]):e["next"] for e in g["edges"]}
            for (p,a),t in d.items():
                if t!="<SOLVED>":continue
                if p<0:self.label[j,a]=1
                else:self.comp[j,p]=1
            for p in range(4):
                bag=[(a,d[p,a]=="<SOLVED>") for a in range(4,N) if (p,a) in d]
                if bag:self.by_p.setdefault(p,[]).append((vector(d[-1,p]),bag))
    def score(self,s,p,compose,retrieval):
        if p<0:
            rates=self.label
            if compose:rates=torch.maximum(rates,.8*self.comp)
            if not retrieval:return rates.mean(0).tolist()
            corr=self.root_vec@vector(s);ix=corr.topk(min(8,len(corr))).indices
            w=F.softmax(corr[ix]*8,dim=0)
            return (w@rates[ix]).tolist()
        bag=self.by_p.get(p,[])
        if retrieval:
            q=vector(s)
            bag=sorted(bag,key=lambda row:-float(row[0]@q))[:8]
        return [sum(int(y) for _,r in bag for a,y in r if a==k)/max(1,len(bag)) for k in range(N)]

def search(g,audited,score,compose,lim):
    if not g["root"]:return None,0
    data={(e["p"],e["a"]):e["next"] for e in g["edges"]}
    queue=[];counter=itertools.count()
    def put_moves(text,p):
        vals=score(text,p,compose)
        for a in range(0 if p<0 else 4,N):
            heapq.heappush(queue,(-vals[a]+(.025 if p>=0 else 0),next(counter),p,a))
    put_moves(g["root"],-1)
    work=0
    while queue and work<lim:
        _,_,p,a=heapq.heappop(queue);work+=1
        key=f"{g['id']}:{p+1}:{a}"
        if key in audited:return ([a] if p<0 else [p,a]),work
        # Read transition only after charging it. Only visited states can spawn children.
        t=data.get((p,a))
        if compose and p<0 and a<4 and t not in (None,g["root"],"<FAILED>","<SOLVED>"):
            put_moves(t,a)
    return None,work

@torch.inference_mode()
def erank(model,strings):
    x,m=collate(strings)
    h,z=model.encoder(x,m)
    def value(t):
        sv=torch.linalg.svdvals(t-t.mean(0))
        p=sv/sv.sum().clamp_min(1e-9)
        return float(torch.exp(-torch.special.xlogy(p,p).sum()))
    return [value(h),value(z)]

def run(args):
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    out=args.out; lock=load(HERE/"lock.json")
    trainrows=load(out/"train.json")
    if args.phase=="train":
        meta={}
        for attn,adaptive in itertools.product((False,True),repeat=2):
            for seed in lock["seeds"]:
                key=f"{'attention' if attn else 'pool'}-{'adaptive' if adaptive else 'fixed'}-{seed}"
                model,d=train(trainrows,attn,adaptive,seed)
                torch.save(model.state_dict(),out/f"{key}.pt");meta[key]=d
                print(key,d,flush=True)
        put(out/"models.json",meta)
        return
    test=load(out/"test.json"); audited=load(out/"audited.json");meta=load(out/"models.json")
    ctrl=Control(trainrows);variants=[];B=lock["budgets"]
    def score_one(key,f,compose):
        rows=[]
        for g in test:
            path,n=search(g,audited,f,compose,max(B))
            rows.append(dict(id=g["id"],work=n,path=path))
        row=dict(key=key,compose=compose,counts=[sum(x["path"] is not None and x["work"]<=b for x in rows) for b in B],
                 rows=rows)
        print(key,compose,row["counts"],flush=True)
        variants.append(row)
    for mode in ("fixed-order","retrieval"):
        for both in (False,True):
            score_one(mode,lambda s,p,c:ctrl.score(s,p,c,mode=="retrieval"),both)
    for key,d in meta.items():
        model=World(key.startswith("attention"))
        model.load_state_dict(torch.load(out/f"{key}.pt",weights_only=True));model.eval()
        visible=[r["root"] for r in test if r["root"]]
        d["holdout_effective_rank_encoder_projector"]=erank(model,visible)
        for mix in (False,True):
            for both in (False,True):
                def policy(s,p,c):
                    pred=modelscores(model,s,p<0,c)
                    return [0.7*a+0.3*b for a,b in zip(pred,ctrl.score(s,p,c,True))] if mix else pred
                score_one(key+("+retrieval" if mix else ""),policy,both)
    ceiling=lambda pred: len({int(k.split(":")[0]) for k in audited if pred(k.split(":"))})
    put(out/"receipt.json",dict(budgets=B,train_rows=len(list(edges(trainrows))),test_count=len(test),
        visible_goals=sum(bool(x["root"]) for x in test),test_edges=sum(len(g["edges"]) for g in test),
        ceiling_flat=ceiling(lambda p:p[1]=="0"),ceiling_composed=ceiling(lambda p:True),
        audit=audited, models=meta,variants=variants))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("phase",choices=("train","evaluate"));p.add_argument("--out",type=Path,required=True)
    run(p.parse_args())
