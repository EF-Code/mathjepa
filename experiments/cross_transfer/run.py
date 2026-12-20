"""Run matched proof repairs without using ProofNet reference proofs."""
import argparse,collections,hashlib,json,re,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).parent
IMPORTS="""import Mathlib.Analysis.InnerProductSpace.Spectrum
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Topology.MetricSpace.ProperSpace
import Mathlib.Topology.MetricSpace.Perfect
import Mathlib.Topology.Baire.CompleteMetrizable
import Mathlib.Topology.Instances.EReal.Lemmas
import Mathlib.Topology.Order.LiminfLimsup
import Aesop
"""
ARMS=("apply","bind_local","bind_facts")
TACTICS=("ct_apply","ct_local_bind","ct_fact_bind")
CUTS=(1,4,8,16,32)
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n")
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def head(path):return subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"],text=True).strip()
def lean(math,source,log):
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/"Check.lean";f.write_text(source)
        with log.open("w") as output:
            p=subprocess.run(["lake","env","lean","-j2",str(f)],cwd=math,stdout=output,stderr=subprocess.STDOUT,timeout=490)
    return p.returncode,log.read_text()

def collect(dataset,split):
    out=[]
    for line in (dataset/"data"/"proofnet-verified-latest.jsonl").open():
        r=json.loads(line)
        sel=(r["textbook"]=="Pugh") if split=="fresh" else (
            r["textbook"]=="Rudin" and re.match(r"Rudin_exercise_[23]_",r["name"]))
        if not sel:continue
        m=re.fullmatch(r"\s*(?:theorem|lemma)\s+\S+(.*?)\s*:=\s*(?:by\s+)?sorry\s*",r["formal_stmt"],re.S)
        h=r["helper"]
        if h and not h.startswith(("noncomputable def ","def ","local notation ","notation ")):m=None
        if not r["header"].startswith("import Mathlib"):m=None
        out.append(dict(id=r["index"],name=r["name"],helper=h,source=r["header"].removeprefix("import Mathlib"),
                        statement=m[1].strip() if m else None,fingerprint=sha(r["formal_stmt"])))
    expected=14 if split=="fresh" else 18
    if len(out)!=expected:raise ValueError("locked split count changed")
    return out

def trace(cases,math,out):
    impl=(HERE/"Transfer.lean").read_text().removeprefix("import Lean\n")
    buf=[IMPORTS,impl,"\nset_option maxHeartbeats 0\nset_option linter.unusedVariables false\n"]
    for c in cases:
        i=c["id"]
        if c["statement"] is None: continue
        buf.append(f'\nnamespace Case{i}\n{c["source"]}\n{c["helper"]}\n'
                   f'example {c["statement"]} := by\n  classical\n  ct_probe "{i}"\n  sorry\nend Case{i}\n')
    rc,s=lean(math,"".join(buf),out/"trace.log")
    got={int(x["id"]):x["rows"] for l in s.splitlines() if l.startswith("CT|") for x in [json.loads(l[3:])]}
    print("Trace status",rc,"goals",len(got),"of",len(cases),"premises",sum(map(len,got.values())),flush=True)
    return [dict(id=c["id"],name=c["name"],fingerprint=c["fingerprint"],visible=c["id"] in got,
                 proposals=got.get(c["id"],[])) for c in cases]

def audit(cases,rows,math,out):
    impl=(HERE/"Transfer.lean").read_text().removeprefix("import Lean\n").split("private def budget",1)[0]
    check=(HERE/"Audit.lean").read_text().removeprefix("import Lean\n")
    buf=[IMPORTS,impl,check]
    reg={}
    for c,row in zip(cases,rows,strict=True):
        i=c["id"]
        if i!=row["id"]:raise ValueError("misordered trace")
        if not row["visible"]:continue
        buf.append(f'\nnamespace Case{i}\n{c["source"]}\n{c["helper"]}\n')
        for a in row["proposals"]:
            n=a["lemma"]
            if re.search(r"[\r\n;]",n):raise ValueError("invalid imported lemma name")
            for j,hit in enumerate(a["win"]):
                if not hit:continue
                tag=f"{i}:{a['idx']}:{j}"; plan=["intros"] if a["intro"] else []
                plan.append(f"{TACTICS[j]} {n}")
                s=f'theorem mj_proof {c["statement"]} := by\n  classical\n'
                s+="".join("  "+t+"\n" for t in plan)
                wrapped=f"set_option maxHeartbeats 120000 in\n"+s
                buf.append(f'\nmj_check "{tag}" '+wrapped)
                reg[tag]=dict(goal=i,index=a["idx"],arm=ARMS[j],name=n,plan=plan,sha256=sha(wrapped))
        buf.append(f"\nend Case{i}\n")
    checked=[]
    for pass_id in range(2):
        rc,s=lean(math,"".join(buf),out/f"audit-{pass_id}.log")
        marks=dict(re.findall(r"^MJAUDIT\|(\d+:\d+:\d+)\|(accepted|rejected)$",s,re.M))
        if not set(marks)<=set(reg):raise ValueError("audit produced unknown certificate")
        checked.append({k:reg[k] for k,v in marks.items() if v=="accepted"})
        print("Replay",pass_id,"status",rc,"accepted",len(checked[-1]),"of",len(reg),flush=True)
    if checked[0]!=checked[1]:raise ValueError("audits disagreed")
    return checked[0]

def report(rows,proofs):
    wins={arm:{} for arm in ARMS}
    for v in proofs.values():
        active=wins[v["arm"]]
        active[v["goal"]]=min(active.get(v["goal"],1<<30),v["index"]+1)
    controls={}
    for name,win in wins.items():
        controls[name]=dict(at={n:sum(i<=n for i in win.values()) for n in CUTS},first=win)
    A,B,C=(set(wins[arm]) for arm in ARMS)
    return dict(n=len(rows),visible=sum(x["visible"] for x in rows),candidate_count=sum(len(x["proposals"]) for x in rows),
        status_counts=collections.Counter(v["apply"] for x in rows for v in x["proposals"]),
        controls=controls,diagnostic=dict(bind_only=sorted(B-A),fact_over_local=sorted(C-B),
        fact_over_apply=sorted(C-A),apply_over_fact=sorted(A-C)),verified=proofs,
        proofs_per_arm={a:sum(v["arm"]==a for v in proofs.values()) for a in ARMS},rows=rows)
def main():
    p=argparse.ArgumentParser();p.add_argument("split",choices=("fresh","regression"))
    p.add_argument("--mathlib",type=Path,required=True);p.add_argument("--proofnet",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    lock=read(HERE/"lock.json")
    assert head(a.mathlib)==lock["mathlib"] and head(a.proofnet)==lock["proofnet"]
    cases=collect(a.proofnet,a.split);rows=trace(cases,a.mathlib,a.out)
    write(a.out/"trace.json",rows)
    r=report(rows,audit(cases,rows,a.mathlib,a.out));write(a.out/"receipt.json",r)
    print("Result",a.split,r["controls"],r["diagnostic"],flush=True)
if __name__=="__main__":main()
