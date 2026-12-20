"""Secondary budgeted replay: try fact binding only after ordinary apply rejects."""
import argparse
from pathlib import Path
from run import CUTS,read,write

def replay(r,assisted):
    audited=set(r["verified"])
    results=[]
    for row in r["rows"]:
        used=0; winner=None
        for p in row["proposals"]:
            if used>=max(CUTS):break
            key=f"{row['id']}:{p['idx']}"
            used+=1
            if f"{key}:0" in audited:
                winner=(used,p["idx"],"apply");break
            if assisted and p["apply"]=="rejected" and used<max(CUTS):
                used+=1
                if f"{key}:2" in audited:
                    winner=(used,p["idx"],"bind_facts");break
        results.append(dict(id=row["id"],attempts=used,winner=winner))
    return dict(solved={b:sum(x["winner"] is not None and x["winner"][0]<=b for x in results) for b in CUTS},
                used=sum(x["attempts"] for x in results),rows=results)

def main():
    p=argparse.ArgumentParser();p.add_argument("folder",type=Path);a=p.parse_args()
    r=read(a.folder/"receipt.json")
    ret={"apply_only":replay(r,False),"retry_after_rejection":replay(r,True)}
    write(a.folder/"portfolio.json",ret)
    print({k:(v["solved"],v["used"]) for k,v in ret.items()})
if __name__=="__main__":main()
