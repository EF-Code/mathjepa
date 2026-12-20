"""Independent native AC calibration on the locked Nat statements."""
import argparse,json
from pathlib import Path
from .audit import blocks,lean_output
from .domain import text,from_json,VARIABLES

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lean",required=True)
    p.add_argument("--holdout",type=Path,required=True)
    a=p.parse_args()
    rows=json.loads(a.holdout.read_bytes())
    code=[]
    for row in rows:
        i=row["id"]
        x,y=map(from_json,(row["src"],row["dst"]))
        code.append(f"theorem proof_{i} ({' '.join(VARIABLES)} : Nat) : {text(x)} = {text(y)} := by ac_rfl\n#print axioms proof_{i}")
    src=blocks(code)
    for _ in range(2): lean_output(a.lean,src,len(rows))
    print(f"Native Lean ac_rfl verified {len(rows)}/{len(rows)} on independent replays.")

if __name__=="__main__": main()
