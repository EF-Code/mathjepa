"""Score typed Lean library moves, including iff orientation and deferred class synthesis."""
import argparse,collections,hashlib,json,re,subprocess,tempfile
from pathlib import Path
H=Path(__file__).parent
IMPORTS="""import Mathlib.Topology.MetricSpace.ProperSpace
import Mathlib.Topology.MetricSpace.Perfect
import Mathlib.Analysis.Normed.Module.FiniteDimension
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Topology.Instances.EReal.Lemmas
import Mathlib.Topology.Order.LiminfLimsup
"""
def git(p):return subprocess.check_output(["git","-C",str(p),"rev-parse","HEAD"],text=True).strip()
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def put(p,d):p.write_text(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n")
def run_lean(math,s,path):
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/"Probe.lean";f.write_text(s)
        with path.open("w") as out:
            cmd=subprocess.run(["lake","env","lean","-j2",str(f)],cwd=math,stdout=out,stderr=subprocess.STDOUT,timeout=240)
    return cmd.returncode,path.read_text()
def cases(proofnet):
    a=[]
    for l in (proofnet/"data"/"proofnet-verified-latest.jsonl").open():
        r=json.loads(l)
        if r["textbook"]=="Munkres":a.append(r)
    out=[]
    for r in sorted(a,key=lambda x:x["index"])[:10]:
        m=re.fullmatch(r"\s*(?:theorem|lemma)\s+\S+(.*?)\s*:=\s*(?:by\s+)?sorry\s*",r["formal_stmt"],re.S)
        out.append(dict(id=r["index"],name=r["name"],statement=m[1].strip() if m else None,
                        helper=r["helper"],opening=r["header"].removeprefix("import Mathlib"),
                        fingerprint=sha(r["formal_stmt"])))
    if [x["id"] for x in out]!=list(range(105,115)):raise ValueError("unexpected locked goal IDs")
    return out

def trace(math,targets,impl,out):
    code=[IMPORTS,impl,"\nset_option maxHeartbeats 0\nset_option linter.unusedVariables false\n"]
    for r in targets:
        if r["statement"] is None:continue
        i=r["id"]
        code.append(f'\nnamespace Case{i}\n{r["opening"]}\n{r["helper"]}\n'
                    f'example {r["statement"]} := by\n  classical\n  dj_probe "{i}"\n  sorry\nend Case{i}\n')
    rc,raw=run_lean(math,"".join(code),out/"trace.log")
    found={int(p["id"]):p for l in raw.splitlines() if l.startswith("DJ|") for p in [json.loads(l[3:])]}
    data=[]
    for r in targets:
        i=r["id"]
        d=found.get(i,dict(rows=[],native=False))
        d.update(id=i,visible=i in found,name=r["name"],fingerprint=r["fingerprint"])
        data.append(d)
    print("trace",rc,len(found),"of",len(targets),flush=True)
    return data
def proof_source(r,label,plan,hb):
    return f'\nmj_check "{label}" set_option maxHeartbeats {hb} in\ntheorem mj_proof {r["statement"]} := by\n  classical\n  try intros\n  '+"\n  ".join(plan)+"\n"
def audit(math,targets,impl,data,out):
    code=[IMPORTS,impl,(H/"Audit.lean").read_text().removeprefix("import Lean\n")]
    keys={}
    for r,d in zip(targets,data,strict=True):
        i=r["id"]
        if i!=d["id"]:raise ValueError("mismatched rows")
        if not d["visible"]:continue
        code.append(f"\nnamespace Case{i}\n{r['opening']}\n{r['helper']}\n")
        for j,p in enumerate(d["rows"]):
            n=p["name"]
            if re.search(r"[\r\n;]",n):raise ValueError("unknown identifier")
            for bit,name in enumerate(("strict","deferred")):
                if not p[name]["solved"]:continue
                label=f"{i}:{j}:{bit}"
                s=proof_source(r,label,[f"dj_apply {n} {p['direction']} {bit}","dj_close"],60000)
                keys[label]=sha(s);code.append(s)
        if d["native"]:
            label=f"{i}:native"
            s=proof_source(r,label,["exact?"],375000)
            keys[label]=sha(s);code.append(s)
        code.append(f"\nend Case{i}\n")
    res=[]
    for k in range(2):
        exitcode,logs=run_lean(math,"".join(code),out/f"audit-{k}.log")
        got=dict(re.findall(r"^MJAUDIT\|(\d+:(?:native|\d+:\d+))\|(accepted|rejected)$",logs,re.M))
        if not set(got)<=set(keys):raise ValueError("unknown audit marks")
        res.append({v:keys[v] for v,mark in got.items() if mark=="accepted"})
        print("audit",k,exitcode,len(res[-1]),"of",len(keys),flush=True)
    if res[0]!=res[1]:raise ValueError("replays disagreed")
    return res[0]
def results(d,verified):
    summaries={}
    for orientation,rank in (("raw","rawRank"),("directions","fullRank")):
        for bit,mode in enumerate(("strict","deferred")):
            hits={};stats=collections.Counter()
            for t in d:
                i=t["id"]
                rr=sorted([(p[rank],j,p) for j,p in enumerate(t["rows"]) if p[rank] is not None])
                for k,j,p in rr:
                    rec=p[mode]
                    stats["attempts"]+=1
                    stats["apply_"+rec["apply"]]+=1
                    stats["close_"+rec["close"]]+=1
                    stats["has_class_obligations"]+=bool(rec["classGoals"])
                    stats["apply_ms"]+=rec["applyMs"];stats["close_ms"]+=rec["closeMs"]
                    if f"{i}:{j}:{bit}" in verified:
                        hits[i]=dict(rank=k+1,name=p["name"],direction=p["direction"])
                        break
            summaries[orientation+"_"+mode]=dict(hits=hits,counts={c:sum(x["rank"]<=c for x in hits.values()) for c in (1,4,8,12)},stats=stats)
    return dict(visible=sum(x["visible"] for x in d),native=[x["id"] for x in d if f"{x['id']}:native" in verified],
                checked=verified,arms=summaries,rows=d)
def main():
    p=argparse.ArgumentParser();p.add_argument("--mathlib",type=Path,required=True);p.add_argument("--proofnet",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    spec=json.loads((H/"lock.json").read_text())
    if git(a.mathlib)!=spec["mathlib"] or spec["dataset"].split(" at ")[1].split(";")[0]!=git(a.proofnet):
        raise ValueError("pinned revision mismatch")
    inp=cases(a.proofnet);impl=(H/"Directions.lean").read_text().removeprefix("import Lean\n")
    data=trace(a.mathlib,inp,impl,a.out);put(a.out/"trace.json",data)
    report=results(data,audit(a.mathlib,inp,impl,data,a.out));put(a.out/"receipt.json",report)
    print({k:v["counts"] for k,v in report["arms"].items()},report["native"],flush=True)
if __name__=="__main__":main()
