"""Small, auditable Nat rewrite domain with three structurally distinct slices."""
from collections import deque
from functools import lru_cache
import random

FAMILIES=("addition","multiplication","mixed")
TIERS=((1,2),(3,4),(5,8))
VARIABLES="abcdefg"
OPS=("+","*")
def tree(xs, family, rng):
    if len(xs)==1:
        return xs[0]
    k=rng.randrange(1,len(xs))
    op={"addition":"+","multiplication":"*"}.get(family)
    return (op or rng.choice(OPS),tree(xs[:k],family,rng),tree(xs[k:],family,rng))

@lru_cache(maxsize=100000)
def moves(x, at=1):
    if isinstance(x,str):
        return ()
    op,a,b=x
    out=[(at,0)]
    if not isinstance(a,str) and a[0]==op: out.append((at,1))
    if not isinstance(b,str) and b[0]==op: out.append((at,2))
    return tuple(out)+moves(a,at*2)+moves(b,at*2+1)

def path(i):
    return tuple(int(c) for c in f"{i:b}"[1:])
def local(x, r):
    o,a,b=x
    if r==0: return (o,b,a)
    if r==1: return (o,a[1],(o,a[2],b))
    if r==2: return (o,(o,a,b[1]),b[2])
    raise ValueError(r)

def edit(x, bits, r):
    if not bits: return local(x,r)
    o,a,b=x
    return (o,a,edit(b,bits[1:],r)) if bits[0] else (o,edit(a,bits[1:],r),b)

@lru_cache(maxsize=180000)
def apply(x,move):
    i,r=move
    return edit(x,path(i),r)

def get(x,bits):
    for b in bits: x=x[b+1]
    return x

def text(x):
    if isinstance(x,str): return x
    o,a,b=x
    return f"({text(a)} {o} {text(b)})"

def cert(i,x,y,plan):
    rows=[]
    src=x
    for at,r in plan:
        p=path(at)
        o,a,b=get(x,p)
        typ="add" if o=="+" else "mul"
        if r==0: lemma=f"Nat.{typ}_comm {text(a)} {text(b)}"
        elif r==1: lemma=f"Nat.{typ}_assoc {text(a[1])} {text(a[2])} {text(b)}"
        else: lemma=f"(Nat.{typ}_assoc {text(a)} {text(b[1])} {text(b[2])}).symm"
        if p:
            def hole(z,h):
                if not h: return "w"
                o,a,b=z
                return f"({text(a)} {o} {hole(b,h[1:])})" if h[0] else f"({hole(a,h[1:])} {o} {text(b)})"
            lemma=f"congrArg (fun w : Nat => {hole(x,p)}) ({lemma})"
        nxt=apply(x,(at,r))
        rows.append(f"    {text(x)} = {text(nxt)} := {lemma}")
        x=nxt
    if x!=y or not rows: raise ValueError("not an exact nonempty proof")
    return f"theorem proof_{i} ({' '.join(VARIABLES)} : Nat) : {text(src)} = {text(y)} := by\n  calc\n"+"\n".join(rows)+f"\n#print axioms proof_{i}"

def nodes(x):
    if not isinstance(x,str):
        yield x[0]
        yield from nodes(x[1]); yield from nodes(x[2])

def ball(x, k):
    dist={x:0}
    q=deque([x])
    while q:
        s=q.popleft()
        d=dist[s]
        if d==k: continue
        for a in moves(s):
            t=apply(s,a)
            if t not in dist:
                dist[t]=d+1
                q.append(t)
    return dist

def freeze():
    rng=random.Random(101803)
    out=[]
    seen=set()
    for f in FAMILIES:
        for low,high in TIERS:
            for _ in range(8):
                for attempt in range(1200):
                    n=5 if high<=4 else 6
                    leaves=list(VARIABLES[:n])
                    rng.shuffle(leaves)
                    x=tree(leaves,f,rng)
                    if f=="mixed" and len(set(nodes(x)))!=2: continue
                    candidates=[(y,d) for y,d in ball(x,high).items()
                                if low<=d<=high and (x,y) not in seen and (y,x) not in seen]
                    if candidates: break
                else: raise RuntimeError(f)
                y,d=rng.choice(candidates)
                seen.add((x,y))
                out.append(dict(id=len(out),family=f,tier=f"{low}-{high}",src=x,dst=y,distance=d))
    return out

def train_trajectories():
    rng=random.Random(5918)
    out=[]
    seen=set()
    for f in FAMILIES:
        for _ in range(1200):
            for retry in range(2000):
                letters=rng.sample(VARIABLES,rng.choice((3,4)))
                x=tree(letters,f,rng)
                if f=="mixed" and len(set(nodes(x)))!=2: continue
                states=[x]; acts=[]
                for _ in range(3):
                    cand=[(a,apply(states[-1],a)) for a in moves(states[-1])]
                    cand=[(a,t) for a,t in cand if t not in states]
                    if not cand: break
                    a,t=rng.choice(cand)
                    acts.append(a);states.append(t)
                if len(acts)==3 and tuple(states) not in seen: break
            else: raise RuntimeError("trajectory quota")
            seen.add(tuple(states))
            out.append((states,acts))
    return out

def from_json(x):
    return x if isinstance(x,str) else (x[0],from_json(x[1]),from_json(x[2]))
