"""Counterfactual replay: remove one forward rule from fact-only recovered proofs."""
import argparse,re
from pathlib import Path
from run import HERE,IMPORTS,TACTICS,collect,head,lean,read,write
RULES=("StrictMono.tendsto_atTop","UniformContinuous.continuous","Continuous.continuousOn","IsCompact.isClosed")

def run(a):
    lock=read(HERE/"lock.json")
    if head(a.mathlib)!=lock["mathlib"] or head(a.proofnet)!=lock["proofnet"]:raise ValueError("revision mismatch")
    r=read(a.out/"receipt.json")
    cases={c["id"]:c for c in collect(a.proofnet,a.split)}
    selected=[]
    for i in r["diagnostic"]["fact_over_local"]:
        candidates=[c for c in r["verified"].values() if c["goal"]==i and c["arm"]=="bind_facts"]
        selected.append(min(candidates,key=lambda c:c["index"]))
    if not selected:
        write(a.out/"ablation.json",dict(selected=[],rules=RULES,accepted={}))
        return
    src=(HERE/"Transfer.lean").read_text()
    fact=src[src.index('macro "ct_fact"'):src.index('syntax "ct_apply "')]
    binder=src[src.index('syntax "ct_fact_bind "'):src.index('private def budget')]
    audit=(HERE/"Audit.lean").read_text().removeprefix("import Lean\n")
    code=[IMPORTS,audit]
    for j,rule in enumerate(("",)+RULES):
        f=fact
        if rule:
            f,n=re.subn(r"^.*\| exact "+re.escape(rule)+r" .*\n","",f,flags=re.M)
            if n!=1:raise ValueError("rule line not found")
        code.extend([f.replace("ct_fact",f"ct_obl_{j}"),binder.replace("ct_fact_bind",f"ct_bind_{j}")
                     .replace("ct_fact",f"ct_obl_{j}")])
    for candidate in selected:
        i=candidate["goal"]; c=cases[i]
        code.append(f"\nnamespace Check{i}\n{c['source']}\n{c['helper']}\n")
        for j in range(len(RULES)+1):
            plan=[q.replace("ct_fact_bind",f"ct_bind_{j}") for q in candidate["plan"]]
            proof=f'theorem mj_proof {c["statement"]} := by\n  classical\n'
            proof+="".join("  "+t+"\n" for t in plan)
            code.append(f'\nmj_check "{i}:{j}" set_option maxHeartbeats 120000 in\n'+proof)
        code.append(f"\nend Check{i}\n")
    rc,s=lean(a.mathlib,"".join(code),a.out/"ablation.log")
    accepted={k for k,v in re.findall(r"^MJAUDIT\|(\d+:\d+)\|(accepted|rejected)$",s,re.M) if v=="accepted"}
    for candidate in selected:
        if f"{candidate['goal']}:0" not in accepted:raise ValueError("full-rule control failed to replay")
    res={c["goal"]:{label:f"{c['goal']}:{j+1}" in accepted for j,label in enumerate(RULES)} for c in selected}
    write(a.out/"ablation.json",dict(selected=selected,accepted_after_removal=res,lean_status=rc))
    print(res,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("split",choices=("fresh","regression"))
    p.add_argument("--mathlib",type=Path,required=True);p.add_argument("--proofnet",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    run(p.parse_args())
