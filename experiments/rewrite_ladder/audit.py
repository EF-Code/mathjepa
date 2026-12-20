import re, subprocess, tempfile
from pathlib import Path
ALLOWED={"propext","Classical.choice","Quot.sound"}

def lean_output(lean, src, expected_count):
    with tempfile.TemporaryDirectory() as name:
        p = Path(name)/"Verify.lean"
        p.write_text(src)
        call = subprocess.run([lean,str(p)],text=True,capture_output=True,timeout=120)
    output = call.stdout+call.stderr
    found = re.findall(r"'(proof_\d+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])",output)
    if call.returncode or len(found) != expected_count or len({n for n,_ in found}) != expected_count:
        raise RuntimeError(output[-4500:] or f"expected {expected_count}, found {len(found)}")
    for _,deps in found:
        if not {d.strip() for d in deps.split(",") if d.strip()} <= ALLOWED:
            raise RuntimeError("unexpected axiom: "+deps)
    return len(found)


def blocks(rows):
    return "\n\n".join(rows)+"\n"


