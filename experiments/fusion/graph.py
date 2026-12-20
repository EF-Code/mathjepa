"""Generate a locked graph of real Lean proof transitions, then audit whole proof scripts."""
import argparse, hashlib, json, re, subprocess, tempfile
from pathlib import Path
from training import statements

HERE=Path(__file__).parent
IMPORTS="""import Mathlib.Analysis.InnerProductSpace.Spectrum
import Mathlib.Algebra.Polynomial.Roots
import Mathlib.Algebra.Polynomial.Derivative
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Topology.MetricSpace.ProperSpace
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Aesop
"""
ACTIONS=["intro","constructor","ext","symm"]+["all_goals "+a for a in
         ("aesop","simp_all","exact?","solve_by_elim","assumption","linarith","ring")]
def sha(text):return hashlib.sha256(text.encode()).hexdigest()
def load(path):return json.loads(path.read_text())
def put(path,x):path.write_text(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n")
def head(repo):return subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()

def lean(mathlib,src,log):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"Trials.lean";p.write_text(src)
        with log.open("w") as dest:
            r=subprocess.run(["lake","env","lean","-j2",str(p)],cwd=mathlib,stdout=dest,stderr=subprocess.STDOUT,timeout=420)
        return r.returncode,log.read_text()

def heldout(proofnet,lock):
    if head(proofnet)!=lock["proofnet"]:raise ValueError("ProofNet revision mismatch")
    cases=[]
    for line in (proofnet/"data/proofnet-verified-latest.jsonl").read_text().splitlines():
        r=json.loads(line)
        if r["index"] not in lock["ids"]:continue
        assert r["textbook"]=="Rudin" and not r["helper"]
        m=re.fullmatch(r"theorem\s+\S+(.*?)\s*:=\s*by\s+sorry\s*",r["formal_stmt"],re.S)
        if m is None:raise ValueError("unsupported statement")
        cases.append(dict(id=r["index"],name=r["name"],opening=r["header"].removeprefix("import Mathlib\n"),
                          goal=m.group(1).strip(),sha=sha(r["formal_stmt"])))
    assert [c["id"] for c in cases]==lock["ids"]
    return cases

def traces(cases,mathlib,out,tag):
    lines=[IMPORTS,(HERE/"Tree.lean").read_text().removeprefix("import Lean\n"),
           "\nset_option maxHeartbeats 0\nset_option linter.unusedVariables false\n"]
    for c in cases:
        i=c["id"]
        lines.append(f'\nsection C{i}\n{c["opening"]}\nexample {c["goal"]} := by\n  classical\n  mj_tree "{i}"\n  sorry\nend C{i}\n')
    rc,output=lean(mathlib,"".join(lines),out/f"{tag}.log")
    rows={int(x["id"]):x for line in output.splitlines() if line.startswith("MJF|")
          for x in [json.loads(line.removeprefix("MJF|"))]}
    all_rows=[]
    for c in cases:
        i=c["id"]
        if i not in rows:
            print("No Lean state:",tag,c["id"],flush=True)
            all_rows.append(dict(id=i,name=c.get("name"),sha=c.get("sha"),root=None,edges=[]))
            continue
        row=rows[i];row.update(id=i,name=c.get("name"),sha=c.get("sha"));all_rows.append(row)
    print(tag,"compiler rc",rc,"roots",len(rows),"/",len(cases),"edges",sum(len(v["edges"]) for v in rows.values()),flush=True)
    put(out/f"{tag}.json",all_rows)
    return all_rows

def audit(test,cases,mathlib,out):
    audit=(HERE/"Audit.lean").read_text().removeprefix("import Lean\n")
    lines=[IMPORTS,audit,"\n"]
    expected={}
    for i,(row,c) in enumerate(zip(test,cases,strict=True)):
        assert row["id"]==c["id"]
        for e in row["edges"]:
            if e["next"]!="<SOLVED>":continue
            a=e["a"];p=e["p"]; label=f'{row["id"]}:{p+1}:{a}'
            path=[a] if p<0 else [p,a]
            recipe="\n".join("  "+ACTIONS[j] for j in path)
            script=f'theorem mj_proof {c["goal"]} := by\n  classical\n{recipe}\n'
            expected[label]=sha(IMPORTS+c["opening"]+"\n"+script)
            lines.extend([f'\nsection Replay{i}_{p+1}_{a}\n',c["opening"],
                          f'\nmj_check "{label}" set_option maxHeartbeats 80000 in\n',
                          script,f'end Replay{i}_{p+1}_{a}\n'])
    serial="".join(lines)
    accepted=[]
    for j in range(2):
        rc,o=lean(mathlib,serial,out/f"audit-{j}.log")
        seen=dict(re.findall(r"^MJAUDIT\|(\d+:\d+:\d+)\|(accepted|rejected)$",o,re.M))
        valid={k:expected[k] for k,v in seen.items() if v=="accepted"}
        accepted.append(valid)
        print("independent audit",j,"rc",rc,"accepted",len(valid),"of",len(expected),flush=True)
    if accepted[0]!=accepted[1]:raise ValueError("proof replay disagreement")
    put(out/"audited.json",accepted[0])

def main():
    p=argparse.ArgumentParser();p.add_argument("--mathlib",type=Path,required=True);p.add_argument("--proofnet",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True);p.add_argument("phase",choices=("train","test","audit"));a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    lock=load(HERE/"lock.json");assert head(a.mathlib)==lock["mathlib"]
    if a.phase=="train":
        cases=[dict(id=i,goal=b,opening="") for i,b in enumerate(statements())]
        traces(cases,a.mathlib,a.out,a.phase)
    else:
        cases=heldout(a.proofnet,lock)
        if a.phase=="test": traces(cases,a.mathlib,a.out,a.phase)
        else:audit(load(a.out/"test.json"),cases,a.mathlib,a.out)
if __name__=="__main__":main()
