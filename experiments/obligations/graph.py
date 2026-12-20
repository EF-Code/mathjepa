"""Extract and audit library-lemma proposals on a locked textbook split."""
import argparse,hashlib,json,re,subprocess,tempfile
from pathlib import Path
from training import statements

HERE=Path(__file__).parent
IMPORTS="""import Mathlib.Analysis.InnerProductSpace.Spectrum
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Topology.MetricSpace.ProperSpace
import Mathlib.Topology.MetricSpace.Perfect
import Mathlib.Topology.Baire.CompleteMetrizable
import Mathlib.Topology.Instances.EReal.Lemmas
import Mathlib.Topology.Order.LiminfLimsup
import Aesop
"""
CLOSER="all_goals (first | (solve_by_elim; done) | (simp_all; done) | (aesop; done))"
NATIVE=("exact?","aesop")
def read(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n")
def hash_text(t):return hashlib.sha256(t.encode()).hexdigest()
def head(p):return subprocess.check_output(["git","-C",str(p),"rev-parse","HEAD"],text=True).strip()

def cases(p):
    lock=read(HERE/"lock.json")
    if head(p)!=lock["proofnet"]:raise ValueError("wrong ProofNet revision")
    rows=[]
    for ln in (p/"data"/"proofnet-verified-latest.jsonl").open():
        r=json.loads(ln)
        if r["textbook"]!="Rudin" or not re.match("Rudin_exercise_[23]_",r["name"]):continue
        m=re.fullmatch(r"theorem\s+\S+(.*?)\s*:=\s*(?:by\s+)?sorry\s*",r["formal_stmt"],re.S)
        if not m or not r["header"].startswith("import Mathlib"):raise ValueError(r["name"])
        h=r["helper"]
        if h and not h.startswith(("noncomputable def ","local notation ")):raise ValueError("unexpected helper")
        rows.append(dict(id=r["index"],name=r["name"],open=r["header"].removeprefix("import Mathlib"),
                         helper=h,goal=m[1].strip(),sha=hash_text(r["formal_stmt"])))
    if len(rows)!=18:raise ValueError("locked membership changed")
    return rows

def run_lean(math,source,log):
    with tempfile.TemporaryDirectory() as dir:
        p=Path(dir)/"Proofs.lean";p.write_text(source)
        with log.open("w") as fo:
            r=subprocess.run(["lake","env","lean","-j2",str(p)],cwd=math,stdout=fo,stderr=subprocess.STDOUT,timeout=480)
        return r.returncode,log.read_text()

def trace(rows,math,dest,label):
    tool=(HERE/"Premises.lean").read_text().removeprefix("import Lean\n")
    env=[IMPORTS,tool,"\nset_option maxHeartbeats 0\nset_option linter.unusedVariables false\n"]
    for r in rows:
        ns=f"Case{r['id']}"
        env.append(f"\nnamespace {ns}\n{r['open']}\n{r['helper']}\n"
                   f'example {r["goal"]} := by\n  classical\n  mj_premises "{r["id"]}"\n  sorry\nend {ns}\n')
    rc,raw=run_lean(math,"".join(env),dest/f"{label}.log")
    seen={int(r["id"]):r for ln in raw.splitlines() if ln.startswith("MJP|") for r in [json.loads(ln[4:])]}
    out=[]
    for r in rows:
        i=r["id"];d=seen.get(i,dict(root=None,native=[],proposals=[]))
        d.update(id=i,name=r.get("name"),sha=r.get("sha"));out.append(d)
    print(label,"rc",rc,"roots",len(seen),"/",len(rows),"proposals",sum(len(r["proposals"]) for r in out),flush=True)
    save(dest/f"{label}.json",out)

def certify(rows,observed,math,dest):
    audit=(HERE/"Audit.lean").read_text().removeprefix("import Lean\n")
    env=[IMPORTS,audit]
    register={}
    for r,row in zip(rows,observed,strict=True):
        if r["id"]!=row["id"]:raise ValueError("misordered trace")
        ns=f"Case{r['id']}"
        env.append(f"\nnamespace {ns}\n{r['open']}\n{r['helper']}\n")
        audit_rows=[(f"{r['id']}:native{n}",[NATIVE[n]],80000) for n in row["native"]]
        for item in row["proposals"]:
            if not item["closed"]:continue
            lemma=item["name"]
            # Names come from Lean's imported constants; don't interpolate line breaks or source syntax.
            if re.search(r"[\r\n;]",lemma):raise ValueError("unexpected identifier")
            plan=["intros"] if item["intro"] else []
            plan.append("apply "+lemma)
            if item["next"]!="<SOLVED>":plan.append(CLOSER)
            audit_rows.append((f"{r['id']}:{item['idx']}",plan,144000 if item["intro"] else 96000))
        for label,plan,hb in audit_rows:
            proof=f'theorem mj_proof {r["goal"]} := by\n  classical\n'
            proof+="".join("  "+t+"\n" for t in plan)
            proof=f"set_option maxHeartbeats {hb} in\n"+proof
            env.append(f'\nmj_check "{label}" '+proof)
            register[label]=dict(plan=plan,hash=hash_text(proof),strict_subgoals=len(plan)>1 and plan[-1]==CLOSER)
        env.append(f"\nend {ns}\n")
    verified=[]
    for i in range(2):
        rc,raw=run_lean(math,"".join(env),dest/f"audit-{i}.log")
        seen=dict(re.findall(r"^MJAUDIT\|(\d+:(?:native)?\d+)\|(accepted|rejected)$",raw,re.M))
        if not set(seen)<=set(register):raise ValueError("unknown audit entries")
        verified.append({k:v for k,v in register.items() if seen.get(k)=="accepted"})
        print("audit",i,"rc",rc,"accepted",len(verified[-1]),"of",len(register),flush=True)
    if verified[0]!=verified[1]:raise ValueError("audit disagreement")
    save(dest/"audit.json",verified[0])

def main():
    p=argparse.ArgumentParser();p.add_argument("phase",choices=("train","test","audit"))
    p.add_argument("--mathlib",type=Path,required=True);p.add_argument("--proofnet",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    if head(a.mathlib)!=read(HERE/"lock.json")["mathlib"]:raise ValueError("wrong mathlib revision")
    if a.phase=="train":
        trace([dict(id=i,goal=x,open="",helper="") for i,x in enumerate(statements())],
              a.mathlib,a.out,"train")
    elif a.phase=="test":trace(cases(a.proofnet),a.mathlib,a.out,"test")
    else:certify(cases(a.proofnet),read(a.out/"test.json"),a.mathlib,a.out)

if __name__=="__main__":main()
