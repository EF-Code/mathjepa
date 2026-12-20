#!/usr/bin/env python3
"""Undergraduate textbook pilot: from-scratch JEPA ranks a fixed slate of Lean tactics."""
import argparse,collections,concurrent.futures,copy,hashlib,json,os,random,re,subprocess,tempfile,time
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F
try:
    from .training import statements
    from .batch import batch
except ImportError:
    from training import statements
    from batch import batch

HERE=Path(__file__).parent
ACTIONS=("assumption","rfl","simp","simp_all","aesop","grind",
         "intro; all_goals aesop","ext; all_goals simp","constructor; all_goals aesop",
         "exact?","intro; all_goals exact?","ext; all_goals aesop")
ALLOWED={"propext","Classical.choice","Quot.sound"}
WIDTH=512
IMPORTS="import Mathlib.Analysis.InnerProductSpace.Spectrum\nimport Mathlib.Algebra.Polynomial.Roots\nimport Mathlib.Algebra.Polynomial.Derivative\nimport Aesop\n"
def digest(x): return hashlib.sha256(x).hexdigest()
def write(path,x): path.write_text(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n")
def git(path): return subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"],text=True).strip()

def run_lean(mathlib,text,timeout=480):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"Bench.lean";p.write_text(text)
        ans=subprocess.run(["lake","env","lean","-j2",str(p)],cwd=mathlib,capture_output=True,text=True,timeout=timeout)
    return ans.returncode, ans.stdout+"\n"+ans.stderr

def benchmark(root,locked):
    if git(root)!=locked["proofnet_verified"]: raise ValueError("wrong ProofNet checkout")
    source=root/"data"/"proofnet-verified-latest.jsonl"
    cases=[]
    for line in source.read_text().splitlines():
        row=json.loads(line)
        if row["textbook"]!=locked["textbook"]: continue
        if row["helper"]: raise ValueError("unsupported helper in locked selection")
        # Never read or pass any reference proof field.
        match=re.fullmatch(r"theorem\s+\S+(.*?)\s*:=\s*by\s+sorry\s*",row["formal_stmt"],re.S)
        if not match: raise ValueError(f"unexpected statement shape: {row['index']}")
        header=row["header"]
        if not header.startswith("import Mathlib\n"): raise ValueError("unexpected header")
        cases.append(dict(id=row["index"],name=row["name"],header=header,
                          body=match.group(1).strip(),statement_sha256=digest(row["formal_stmt"].encode())))
    if [x["id"] for x in cases]!=locked["ids"]: raise ValueError("locked test membership changed")
    return cases

def trace(cases,mathlib,hb,phase,logpath):
    template=(HERE/"Probe.lean").read_text()
    assert template.startswith("import Lean\n")
    # Use distinct header scopes; anonymous examples cannot be cited as lemmas.
    lines=[IMPORTS,template.removeprefix("import Lean\n"),
           "\nset_option linter.unusedTactic false\nset_option linter.unusedVariables false\n",
           f"set_option maxHeartbeats {hb}\n"]
    for index,c in enumerate(cases):
        header=c["header"].removeprefix("import Mathlib\n")
        lines.extend([f"\nsection Sec{index}\n",header,"\n"])
        for a,script in enumerate(ACTIONS):
            lines.append(f'\nexample {c["body"]} := by\n  classical\n  mj_trial "{c["id"]}:{a}" =>\n    {script}\n  sorry\n')
        lines.append(f"\nend Sec{index}\n")
    n,output=run_lean(mathlib,"".join(lines))
    logpath.write_text(output)
    found={}
    for line in output.splitlines():
        if line.startswith("MJ|"):
            p=json.loads(line[3:]);i,a=map(int,p.pop("label").split(":"))
            if (i,a) in found: raise ValueError("duplicate trial")
            found[i,a]=p
    ids={c["id"] for c in cases}
    missing={(i,a) for i in ids for a in range(len(ACTIONS))}-set(found)
    if n or missing: print(phase,"Lean command status",n,"missing trials",len(missing),flush=True)
    matrix={i:{a:found.get((i,a)) for a in range(len(ACTIONS))} for i in sorted(ids)}
    for r in matrix.values():
        if len({v["root"] for v in r.values() if v is not None})>1:
            raise ValueError("tactic candidates did not share identical inputs")
    return matrix

def tokens(s):
    return re.findall(r"<FAILED>|<SOLVED>|<GOAL>|[\w.'?]+|[^\s]",s)

def features(s):
    ts=tokens(s)
    count=collections.Counter(ts+[a+"\x1f"+b for a,b in zip(ts,ts[1:])])
    v=torch.zeros(WIDTH)
    for k,n in count.items():
        h=int.from_bytes(hashlib.blake2s(k.encode(),digest_size=4).digest(),"little")
        v[h%WIDTH]+=(1 if h&1024 else -1)*(n**0.5)
    return F.normalize(v,dim=0)

class World(nn.Module):
    def __init__(self):
        super().__init__()
        self.enc=nn.Sequential(nn.Linear(WIDTH,128),nn.GELU(),nn.Linear(128,48))
        self.a=nn.Embedding(len(ACTIONS),24)
        self.step=nn.Sequential(nn.Linear(72,128),nn.GELU(),nn.Linear(128,48))
    def forward(self,x,a):
        z=self.enc(x)
        return z+self.step(torch.cat([z,self.a(a)],dim=-1))

def train(data,seed):
    xs,aa,ys=data
    torch.manual_seed(seed)
    model=World()
    slow=copy.deepcopy(model.enc).requires_grad_(False)
    opt=torch.optim.AdamW(model.parameters(),lr=.001)
    for _ in range(30):
        for ix in torch.randperm(len(xs)).split(96):
            pred=model(xs[ix],aa[ix])
            with torch.no_grad(): target=slow(ys[ix])
            z=model.enc(torch.cat([xs[ix],ys[ix]],dim=0))
            z=z-z.mean(0);cov=z.T@z/(len(z)-1);v=cov.diag()
            loss=F.mse_loss(pred,target)+F.relu(1-(v+.0001).sqrt()).mean()+.01*(cov-torch.diag(v)).square().mean()
            opt.zero_grad(set_to_none=True);loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(),4);opt.step()
            with torch.no_grad():
                for e,p in zip(slow.parameters(),model.enc.parameters(),strict=True):e.lerp_(p,.04)
    return model.eval(),float(loss.detach())

@torch.inference_mode()
def rank(model,root):
    x=features(root).expand(len(ACTIONS),-1)
    goal=model.enc(features("<SOLVED>"))
    p=F.cosine_similarity(model(x,torch.arange(len(ACTIONS))),goal[None,:]).tolist()
    return sorted(range(len(ACTIONS)),key=lambda a:(-p[a],a))

def fixed_portfolio(obs):
    remaining=set(obs);available=set(range(len(ACTIONS)));order=[]
    coverage={a:{i for i in obs if obs[i][a] and obs[i][a]["solved"]} for a in available}
    while available:
        a=min(available,key=lambda a:(-len(remaining&coverage[a]),-len(coverage[a]),a))
        remaining-=coverage[a];available.remove(a);order.append(a)
    return order

def verify_one(mathlib,case,a,hb,certdir):
    body=case["body"]
    code=IMPORTS+case["header"].removeprefix("import Mathlib\n")+f"\n\nset_option maxHeartbeats {hb} in\ntheorem mj_proof {body} := by\n  classical\n  {ACTIONS[a]}\n\n#print axioms mj_proof\n"
    try: rc,out=run_lean(mathlib,code,timeout=90)
    except subprocess.TimeoutExpired: return "replay_timeout",None
    m=re.search(r"'mj_proof' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])",out)
    if rc or not m: return "replay_failed",None
    if not {x.strip() for x in (m.group(1) or "").split(",") if x.strip()}<=ALLOWED:
        return "audit_failed",None
    certdir.mkdir(parents=True,exist_ok=True)
    (certdir/f"{case['id']}-{a}.lean").write_text(code)
    return "accepted",digest(code.encode())

def summarize(matrix,order,roots,verified,budgets):
    counts={};cases=[]
    for i,o in order.items():
        win=next((k+1 for k,a in enumerate(o) if verified.get((i,a),(None,None))[0]=="accepted"),None)
        cost=sum(matrix[i][a]["ms"] for a in o[:(win if win is not None else max(budgets))] if matrix[i][a] is not None)
        cases.append(dict(id=i,order=o,first_success=win,trial_ms=cost))
    for b in budgets: counts[b]=sum(c["first_success"] is not None and c["first_success"]<=b for c in cases)
    return dict(counts=counts,cases=cases)

def main():
    p=argparse.ArgumentParser();p.add_argument("--mathlib",type=Path,required=True)
    p.add_argument("--proofnet",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    lock=json.loads((HERE/"lock.json").read_text())
    if git(args.mathlib)!=lock["mathlib"]: raise ValueError("wrong Mathlib checkout")
    if "version "+lock["lean"]+"," not in subprocess.check_output(["lean","--version"],text=True):
        raise ValueError("wrong Lean version")
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    hb=lock["per_trial_heartbeats"]
    tr=[dict(id=i,body=b,header="import Mathlib\n") for i,b in enumerate(statements())]
    obs=trace(tr,args.mathlib,hb,"train",out/"train.trace")
    rows=[(r["root"],a,r["next"]) for acts in obs.values() for a,r in acts.items() if r]
    ds=(torch.stack([features(x) for x,a,y in rows]),torch.tensor([a for x,a,y in rows]),
        torch.stack([features(y) for x,a,y in rows]))
    print("Training transitions:",len(rows),"from",len(tr),"authored statements",flush=True)
    base=fixed_portfolio(obs)
    models={}
    for seed in lock["seeds"]:
        model,loss=train(ds,seed)
        models[seed]=(model,loss)
        torch.save(model.state_dict(),out/f"jepa-{seed}.pt")
        print("Training complete:",seed,loss,flush=True)
    held=benchmark(args.proofnet,lock)
    matrix=trace(held,args.mathlib,hb,"test",out/"holdout.trace")
    roots={i:next((r["root"] for r in acts.values() if r),"") for i,acts in matrix.items()}
    ranked={s:{i:rank(model,x) for i,x in roots.items()} for s,(model,_) in models.items()}
    jobs=[(c,a) for c in held for a,r in matrix[c["id"]].items() if r and r["solved"]]
    print("Potential proof replays:",len(jobs),"visible holdout states:",sum(bool(x) for x in roots.values()),flush=True)
    jobs=[(c,a,ACTIONS[a]) for c,a in jobs]
    verified=batch(args.mathlib,jobs,hb,out/"proofs",run_lean,IMPORTS)
    identical=batch(args.mathlib,jobs,hb,out/"proofs-second",run_lean,IMPORTS)
    if identical!=verified: raise ValueError("independent audit disagreement")
    variants={"fixed":{i:base for i in roots}}
    variants.update({f"jepa-{seed}":o for seed,o in ranked.items()})
    reports={k:summarize(matrix,o,roots,verified,lock["budgets"]) for k,o in variants.items()}
    receipt=dict(imports=IMPORTS.splitlines(),training_statements=len(tr),training_trials=len(rows),parameters=sum(p.numel() for p in World().parameters()),
        training_statement_sha256=digest("\n".join(statements()).encode()),
        training_trace_sha256=digest((out/"train.trace").read_bytes()),torch=torch.__version__,
        training_losses={s:loss for s,(_,loss) in models.items()},budgets=lock["budgets"],fixed_order=base,actions=ACTIONS,
        holdout=[dict(id=c["id"],name=c["name"],statement_sha256=c["statement_sha256"],
          traced_actions=sum(r is not None for r in matrix[c["id"]].values())) for c in held],
        candidate_results=[dict(id=i,action=a,status=status,proof_sha256=sha) for (i,a),(status,sha) in sorted(verified.items())],
        suite_ceiling=len({i for (i,a),(status,_) in verified.items() if status=="accepted"}),
        unique_exact_hits={str(a):sum((i,a) in verified and verified[i,a][0]=="accepted" for i in roots) for a in range(len(ACTIONS))},
        evaluations=reports)
    write(out/"results.json",receipt)
    print("Verified slate ceiling:",receipt["suite_ceiling"],"results:",{k:v["counts"] for k,v in reports.items()},flush=True)

if __name__=="__main__": main()
