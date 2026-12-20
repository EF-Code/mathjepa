"""Run the locked ProofJEPA rewrite ladder and independently audit its proofs."""
import argparse, hashlib, heapq, json, time, subprocess
from collections import deque
from copy import deepcopy
from functools import lru_cache
from itertools import count
from pathlib import Path
import torch
from torch import nn
import torch.nn.functional as F
from .audit import lean_output, blocks
from .domain import apply, ball, cert, from_json, moves, path, train_trajectories

BUDGETS=(16,48,128)
SEEDS=(17,29,43)
EPOCHS=16
HOLDOUT_SHA="b222318195465c7d7fe99ce1e2f45defae7a73646a6fe1e4a5d2b4b1cb4b38fd"

@lru_cache(maxsize=80000)
def tok(x):
    def pre(s):
        return (s,) if isinstance(s,str) else (s[0],)+pre(s[1])+pre(s[2])
    t=["abcdefg+*".index(s)+1 for s in pre(x)]
    return t+[0]*(11-len(t))

def enc(xs): return torch.tensor([tok(x) for x in xs],dtype=torch.long)
def a_id(a): return a[0]*3+a[1]

class World(nn.Module):
    def __init__(self):
        super().__init__()
        self.token=nn.Embedding(10,16,padding_idx=0)
        self.state=nn.Sequential(nn.Flatten(),nn.Linear(176,128),nn.GELU(),nn.Linear(128,48))
        self.position=nn.Embedding(64,20)
        self.rule=nn.Embedding(3,8)
        self.predict=nn.Sequential(nn.Linear(76,128),nn.GELU(),nn.Linear(128,48))
    def encode(self, t): return self.state(self.token(t))
    def step(self,z,a):
        return z+self.predict(torch.cat((z,self.position(a//3),self.rule(a%3)),dim=-1))

def tensors(trajectories):
    states=torch.stack([enc(xs) for xs,_ in trajectories])
    actions=torch.tensor([[a_id(a) for a in aa] for _,aa in trajectories])
    pairs=[]; goals=[]
    for ss,_ in trajectories:
        start,goal=ss[0],ss[3]
        dist=distances(goal)
        good,bad=[],[]
        for a in moves(start):
            (good if dist[apply(start,a)]<dist[start] else bad).append(a_id(a))
        if not good: raise AssertionError("training goals must be reachable")
        # Two labels with zero weight for a missing negative; no holdout access.
        pairs.append((good[0],bad[0] if bad else good[0],int(bool(bad))))
        goals.append(goal)
    return states,actions,torch.tensor(pairs),enc(goals)

@lru_cache(maxsize=3500)
def distances(x): return ball(x,120)

def train(data,seed,kind):
    x,a,pairs,goals=data
    torch.manual_seed(seed)
    model=World()
    ema=deepcopy(model).requires_grad_(False)
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    start=time.perf_counter()
    for _ in range(EPOCHS):
        for ids in torch.randperm(len(x)).split(96):
            z=model.encode(x[ids,0,:])
            if kind=="progress":
                g=model.encode(goals[ids])
                labels=pairs[ids]
                p=F.cosine_similarity(model.step(z,labels[:,0]),g)*5
                n=F.cosine_similarity(model.step(z,labels[:,1]),g)*5
                w=labels[:,2]
                loss=(F.softplus(-p).sum()+(F.softplus(n)*w).sum())/(len(ids)+w.sum())
            else:
                with torch.no_grad():
                    target=ema.encode(x[ids].flatten(0,1)).reshape(len(ids),4,-1)
                pred=z; terms=[]
                for j in range(1 if kind=="one" else 3):
                    pred=model.step(pred,a[ids,j])
                    terms.append(F.mse_loss(pred,target[:,j+1,:]))
                online=model.encode(x[ids].flatten(0,1))
                v=online-online.mean(0)
                cov=v.T@v/(len(v)-1)
                var=cov.diag()
                loss=sum(terms)/len(terms)+F.relu(1-(var+.0001).sqrt()).mean()+.01*(cov-torch.diag(var)).square().sum()/len(var)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(),4)
            opt.step()
            if kind!="progress":
                with torch.no_grad():
                    for q,p in zip(ema.parameters(),model.parameters(),strict=True): q.lerp_(p,.03)
    return model.eval(),float(loss.detach()),time.perf_counter()-start

@lru_cache(maxsize=2048)
def disjoint(i,j):
    p,q=path(i),path(j)
    k=min(len(p),len(q))
    return p[:k]!=q[:k]

@torch.inference_mode()
def search(x, goal, model, budget, roll=False, action_space=moves):
    visited={x}; c=count(); frontier=[]
    g=None if model is None else model.encode(enc([goal]))
    def add(s, sofar):
        mm=action_space(s)
        if model is None:
            scores=[0.0]*len(mm)
        else:
            aa=torch.tensor([a_id(a) for a in mm],dtype=torch.long)
            if not len(aa): return
            z=model.step(model.encode(enc([s])).expand(len(aa),-1),aa)
            raw=1-F.cosine_similarity(z,g)
            scores=raw.tolist()
            if roll:
                ii,jj=zip(*[(k,j) for k,a in enumerate(mm) for j,b in enumerate(mm)
                           if disjoint(a[0],b[0])]) if any(disjoint(a[0],b[0]) for a in mm for b in mm) else ((),())
                if ii:
                    iz,jz=torch.tensor(ii),torch.tensor(jj)
                    d2=(1-F.cosine_similarity(model.step(z[iz],aa[jz]),g)).tolist()
                    for k,d in zip(ii,d2): scores[k]=min(scores[k],.5*(float(raw[k])+d)+.04)
        for a,value in zip(mm,scores,strict=True):
            heapq.heappush(frontier,(value+(.035 if model is not None else 1)*len(sofar),next(c),s,a,sofar))
    add(x,())
    used=0
    while frontier and used<budget:
        _,_,s,a,sofar=heapq.heappop(frontier)
        t=apply(s,a);used+=1
        if t==goal: return sofar+(a,),used
        if t not in visited:
            visited.add(t);add(t,sofar+(a,))
    return None,used

def bidir(x, y, budget, action_space=moves):
    # Alternates by frontier size; counts each application on both sides.
    qs=[deque([x]),deque([y])]
    paths=[{x:()},{y:()}]
    used=0
    while all(qs) and used<budget:
        side=int(len(qs[1])<len(qs[0]))
        cur=qs[side].popleft()
        for a in action_space(cur):
            if used>=budget: break
            nxt=apply(cur,a);used+=1
            if nxt in paths[side]: continue
            paths[side][nxt]=paths[side][cur]+(a,)
            if nxt in paths[1-side]:
                f,b=(p[nxt] for p in paths)
                return f+tuple((i,{0:0,1:2,2:1}[r]) for i,r in reversed(b)),used
            qs[side].append(nxt)
    return None,used

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean",required=True)
    parser.add_argument("--holdout",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
    lean=args.lean
    version=subprocess.check_output([lean,"--version"],text=True).strip()
    if "version 4.34.0," not in version: raise RuntimeError(version)
    raw=args.holdout.read_bytes()
    if sha(raw)!=HOLDOUT_SHA: raise RuntimeError("holdout hash mismatch")
    frozen=json.loads(raw)
    if len(frozen)!=72: raise RuntimeError("holdout is incomplete")
    out=args.out; out.mkdir(parents=True,exist_ok=True)
    try:
        lean_output(lean,"theorem proof_0 : False := by sorry\n#print axioms proof_0",1)
    except RuntimeError as e:
        if "unexpected axiom: sorryAx" not in str(e): raise
    else: raise RuntimeError("invalid audit")
    tr=train_trajectories()
    edges=dict.fromkeys((ss[i],a,ss[i+1]) for ss,aa in tr for i,a in enumerate(aa))
    clean=list(edges)
    check_hashes=[]
    for j in range(0,len(clean),600):
        source=blocks([cert(k,x,y,(a,)) for k,(x,a,y) in enumerate(clean[j:j+600])])
        lean_output(lean,source,len(clean[j:j+600]))
        check_hashes.append(sha(source.encode()))
    print("Training edges audited",len(clean),flush=True)
    data=tensors(tr)
    reports=[]
    def evaluate(arm,model,seed,meta,roll=False):
        records=[]; cs=[]
        # Each arm sees the same allowed precomputed action descriptors; do not
        # warm symbolic outcomes from another arm for the measured run.
        apply.cache_clear()
        start=time.perf_counter()
        for row in frozen:
            x,y=map(from_json,(row["src"],row["dst"]))
            if arm=="bidir": plan,used=bidir(x,y,BUDGETS[-1])
            else: plan,used=search(x,y,model,BUDGETS[-1],roll)
            if plan is not None: cs.append((row["id"],x,y,plan))
            records.append(dict(id=row["id"],family=row["family"],tier=row["tier"],
                                used=used,plan=plan))
        elapsed=time.perf_counter()-start
        source=blocks([cert(*args) for args in cs])
        if cs:
            for _ in range(2): lean_output(lean,source,len(cs))
            (out/f"{arm}-{seed}.lean").write_text(source)
        report=dict(arm=arm,seed=seed,training=meta,seconds=elapsed,proof_count=len(cs),
                    certificate_sha256=sha(source.encode()),rows=records)
        reports.append(report)
        print(arm,seed,len(cs),elapsed,flush=True)

    evaluate("fixed",None,None,None)
    evaluate("bidir",None,None,None)
    for seed in SEEDS:
        for kind in ("one","multi","progress"):
            model,loss,seconds=train(data,seed,kind)
            meta=dict(loss=loss,seconds=seconds)
            evaluate(kind,model,seed,meta)
            if kind=="multi": evaluate("rollout",model,seed,meta,roll=True)
            (out/"checkpoints").mkdir(exist_ok=True)
            torch.save(model.state_dict(),out/"checkpoints"/f"{kind}-{seed}.pt")
    report=dict(lean=version,torch=torch.__version__,holdout_sha256=sha(raw),
                epochs=EPOCHS,budgets=BUDGETS,seeds=SEEDS,training_trajectories=len(tr),
                parameter_count=sum(p.numel() for p in World().parameters()),
                training_edges=len(edges),training_batch_hashes=check_hashes,
                results=reports)
    (out/"receipt.json").write_text(json.dumps(report,separators=(",",":"))+"\n")
if __name__=="__main__": main()
