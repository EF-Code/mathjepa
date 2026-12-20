"""Same strategy/heartbeats as individual replay, with environment-isolated commands."""
import hashlib,re
from pathlib import Path

def batch(mathlib,jobs,hb,certdir,run_lean,imports):
    if not jobs: return {}
    audit=(Path(__file__).parent/"Audit.lean").read_text().removeprefix("import Lean\n")
    lines=[imports,audit]
    code={}
    for k,(case,a,script) in enumerate(jobs):
        header=case["header"]
        term=f'theorem mj_proof {case["body"]} := by\n  classical\n  {script}\n'
        decl=f"set_option maxHeartbeats {hb} in\n"+term
        label=f'{case["id"]}:{a}'
        # Each inner command restores its environment, so a previous certificate
        # cannot supply the answer to a later one.
        lines.append(f'\nsection Replay{k}\n'+header.removeprefix("import Mathlib\n")
                     +f'\n\nmj_check "{label}" '+decl+f'\nend Replay{k}\n')
        code[label]=imports+header.removeprefix("import Mathlib\n")+"\n\n"+decl+"\n#print axioms mj_proof\n"
    rc,out=run_lean(mathlib,"".join(lines),timeout=300)
    seen=dict(re.findall(r"^MJAUDIT\|(\d+:\d+)\|(accepted|rejected)$",out,re.M))
    if set(seen)!=set(code): raise RuntimeError(out[-6000:])
    certdir.mkdir(parents=True,exist_ok=True)
    result={}
    for label,src in code.items():
        i,a=map(int,label.split(":"))
        h=None
        if seen[label]=="accepted":
            (certdir/f"{i}-{a}.lean").write_text(src)
            h=hashlib.sha256(src.encode()).hexdigest()
        result[i,a]=(seen[label],h)
    return result
