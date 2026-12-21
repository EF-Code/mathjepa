"""Trace an expanded shared pool; independently replay all matched closure scripts."""
import argparse, concurrent.futures as cf, hashlib, json, os, re, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"obligations"))
import graph as prior
from controls import groups

LOCK=json.loads((HERE/"lock.json").read_text())

def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()

def panel(proofnet):
    out=[]
    # Although the public dataset contains multiple fields, proof text is never
    # included in the output, ranking views, or any Lean source in this run.
    for ln in (proofnet/"data"/"proofnet-verified-latest.jsonl").open():
        r=json.loads(ln)
        i=r["index"]
        if not (r["textbook"]=="Munkres" and 115<=i<=134):
            continue
        m=re.fullmatch(r"\s*(?:theorem|lemma)\s+\S+(.*?)\s*:=\s*(?:by\s+)?sorry\s*",r["formal_stmt"],re.S)
        if not m or not r["header"].startswith("import Mathlib"):
            raise ValueError(r["name"])
        out.append(dict(id=i,name=r["name"],open=r["header"].removeprefix("import Mathlib"),
                        helper=r["helper"],goal=m[1].strip(),sha=sha(r["formal_stmt"]),family="Munkres"))
    out.sort(key=lambda r:r["id"])
    assert [r["id"] for r in out]==list(range(115,135))
    assert len(groups)==5 and all(len(g)==6 for g in groups.values())
    for family,goals in groups.items():
        for j,g in enumerate(goals,1):
            out.append(dict(id=1000+len(out),name=f"{family}-{j}",open="open Set Filter\nopen scoped Topology",
                            helper="",goal=g,sha=sha(g),family=family))
    return out

def trace_chunk(rows,math,out,cap):
    if not 1<=cap<=48: raise ValueError("unexpected cap")
    tool=(prior.HERE/"Premises.lean").read_text().removeprefix("import Lean\n")
    assert tool.count("selected.size >= 16")==1
    tool=tool.replace("selected.size >= 16",f"selected.size >= {cap}")
    # Native diagnostics do not seed the shared candidate list.
    tool=tool.replace("let nativeTactics := #[(← `(tactic| exact?)), (← `(tactic| aesop))]",
                      "let nativeTactics := #[(← `(tactic| exact?))]")
    c=[prior.IMPORTS,tool,"\nset_option maxHeartbeats 0\nset_option linter.unusedVariables false\n"]
    for r in rows:
        i=r["id"]
        c.append(f"\nnamespace Case{i}\n{r['open']}\n{r['helper']}\n"
                 f'example {r["goal"]} := by\n  classical\n  mj_premises "{i}"\n  sorry\nend Case{i}\n')
    prior.save(out/"manifest.json",rows) if len(rows)==1 else None
    rc,raw=prior.run_lean(math,"".join(c),out/"trace.log")
    ok={int(x["id"]):x for l in raw.splitlines() if l.startswith("MJP|") for x in [json.loads(l[4:])]}
    observed=[]
    for r in rows:
        d=ok.get(r["id"],dict(root=None,native=[],proposals=[]))
        d.update(id=r["id"],name=r["name"],sha=r["sha"],family=r["family"])
        observed.append(d)
    prior.save(out/"test.json",observed)
    return observed,rc

def main():
    p=argparse.ArgumentParser();p.add_argument("phase",choices=("train","trace","audit"))
    for k in ("mathlib","proofnet","out"): p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--workers",type=int,default=4)
    a=p.parse_args(); a.mathlib=a.mathlib.resolve(); a.out.mkdir(parents=True,exist_ok=True)
    for n,fp in LOCK["file_sha256"].items():
        if hashlib.sha256((HERE/n).read_bytes()).hexdigest()!=fp: raise ValueError("protocol files changed")
    for n,path in (("mathlib",a.mathlib),("proofnet",a.proofnet)):
        if prior.head(path)!=LOCK["revisions"][n]: raise ValueError(f"incorrect {n} revision")
    if a.phase=="train":
        prior.trace([dict(id=i,goal=x,open="",helper="") for i,x in enumerate(prior.statements())],a.mathlib,a.out,"train")
        return
    prior.IMPORTS="".join(f"import {line}\n" for line in (HERE/"imports.txt").read_text().splitlines())+"import Aesop\n"
    targets=panel(a.proofnet)
    prior.save(a.out/"manifest.json",targets)
    blocks=[targets[j:j+2] for j in range(0,len(targets),2)]
    def work(block):
        d=a.out/str(block[0]["id"]);d.mkdir(exist_ok=True)
        if a.phase=="trace":
            observed,rc=trace_chunk(block,a.mathlib,d,48)
            print("trace",d.name,rc,sum(bool(x["root"]) for x in observed),sum(len(x["proposals"]) for x in observed),flush=True)
            return observed
        observed=prior.read(d/"test.json")
        prior.certify(block,observed,a.mathlib,d)
        checked=prior.read(d/"audit.json")
        print("checked",d.name,len(checked),flush=True)
        return checked
    with cf.ThreadPoolExecutor(max_workers=a.workers) as pool:
        done=list(pool.map(work,blocks))
    if a.phase=="trace":
        data=sum(done,[])
        prior.save(a.out/"test.json",data)
        blind=[{**r,"native":[],"proposals":[{k:q[k] for k in ("idx","intro","name","type","view")} for q in r["proposals"]]} for r in data]
        prior.save(a.out/"blind.json",blind)
    else:
        prior.save(a.out/"audit.json",{k:v for part in done for k,v in part.items()})

if __name__=="__main__":main()
