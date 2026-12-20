"""Previously solved statements, strictly separated from the locked primary test."""
import argparse,json,re
from pathlib import Path
from graph import trace,certify,read,head,HERE,hash_text

IDS=(15,24,164,169,199)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--mathlib",type=Path,required=True)
    p.add_argument("--proofnet",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    lock=read(HERE/"lock.json")
    assert head(a.proofnet)==lock["proofnet"] and head(a.mathlib)==lock["mathlib"]
    items=[]
    for l in (a.proofnet/"data"/"proofnet-verified-latest.jsonl").open():
        r=json.loads(l)
        if r["index"] not in IDS:continue
        assert not r["helper"]
        stmt=re.fullmatch(r"theorem\s+\S+(.*?)\s*:=\s*(?:by\s+)?sorry\s*",r["formal_stmt"],re.S)
        if not stmt:raise ValueError(r["name"])
        items.append(dict(id=r["index"],name=r["name"],open=r["header"].removeprefix("import Mathlib"),
            helper="",goal=stmt[1].strip(),sha=hash_text(r["formal_stmt"])))
    assert tuple(r["id"] for r in items)==IDS
    trace(items,a.mathlib,a.out,"test")
    certify(items,read(a.out/"test.json"),a.mathlib,a.out)
if __name__=="__main__":main()
