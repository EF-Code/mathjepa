"""Audit completed statements when a long-running batch needs a partial checkpoint."""
import argparse,json
from pathlib import Path
from run import HERE,audit,collect,head,read,report,write

def recover(logs):
    got={}
    for p in logs:
        for line in p.read_text().splitlines():
            if not line.startswith("CT|"):continue
            try:rec=json.loads(line[3:])
            except json.JSONDecodeError:continue # only a complete JSON event counts
            i=int(rec["id"])
            if i in got:
                def strip_ms(rows):return [{k:v for k,v in r.items() if k!="ms"} for r in rows]
                if strip_ms(got[i])!=strip_ms(rec["rows"]):raise ValueError(f"recovery disagreed on {i}")
            got[i]=rec["rows"]
    return got

def main():
    p=argparse.ArgumentParser();p.add_argument("split",choices=("fresh","regression"))
    p.add_argument("--mathlib",type=Path,required=True);p.add_argument("--proofnet",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True);p.add_argument("logs",type=Path,nargs="+")
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    lock=read(HERE/"lock.json")
    assert head(a.mathlib)==lock["mathlib"] and head(a.proofnet)==lock["proofnet"]
    cases=collect(a.proofnet,a.split);got=recover(a.logs)
    rows=[dict(id=c["id"],name=c["name"],fingerprint=c["fingerprint"],visible=c["id"] in got,
               proposals=got.get(c["id"],[])) for c in cases]
    r=report(rows,audit(cases,rows,a.mathlib,a.out));write(a.out/"receipt.json",r)
    print("Audited",r["visible"],"of",r["n"],r["controls"])
if __name__=="__main__":main()
