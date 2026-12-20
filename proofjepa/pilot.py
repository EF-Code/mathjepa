"""Pre-registered CPU smoke: JEPA vs matched contrastive and fixed action order."""
import argparse
from copy import deepcopy
import hashlib
import heapq
from itertools import count
import json
from pathlib import Path
import re
import subprocess
import tempfile
import time

import torch
from torch import nn
from torch.nn import functional as F

from .domain import (WIDTH, TOKENS, N_ACTIONS, encode, action_id, actions, apply,
                     certificate, make_holdout, train_edges)

VERSION = "4.34.0"
BUDGETS = (8, 32, 96)
SEEDS = (17, 29, 43)
EPOCHS = 18
BATCH = 64
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


class World(nn.Module):
    def __init__(self):
        super().__init__()
        self.token = nn.Embedding(len(TOKENS)+1, 12, padding_idx=0)
        self.state = nn.Sequential(nn.Flatten(), nn.Linear(WIDTH*12, 96), nn.GELU(), nn.Linear(96,32))
        # Compositional path embedding shares statistical strength across deep positions.
        self.path = nn.Embedding((N_ACTIONS//5), 16)
        self.rule = nn.Embedding(5, 8)
        self.predict = nn.Sequential(nn.Linear(56,96),nn.GELU(),nn.Linear(96,32))

    def enc(self, x):
        return self.state(self.token(x))

    def step(self, z, a):
        return z + self.predict(torch.cat((z, self.path(a//5), self.rule(a%5)), dim=-1))


def tensors(edges):
    return (torch.tensor([encode(x) for x, _, _ in edges]),
            torch.tensor([action_id(act) for _,act,_ in edges]),
            torch.tensor([encode(y) for _,_,y in edges]))


def train(edges, seed, objective):
    torch.manual_seed(seed)
    model = World()
    target = deepcopy(model).requires_grad_(False)
    opt = torch.optim.AdamW(model.parameters(), lr=.002)
    x, a, y = tensors(edges)
    loss_value = 0.
    for _ in range(EPOCHS):
        for ix in torch.randperm(len(x)).split(BATCH):
            pred = model.step(model.enc(x[ix]), a[ix])
            if objective == "jepa":
                # Pure latent objective. Variance floor and covariance penalty
                # apply to both the context and successor online encodings.
                online = model.enc(torch.cat((x[ix],y[ix])))
                centered = online - online.mean(0)
                cov = centered.T @ centered/(len(online)-1)
                off = cov - torch.diag(cov.diag())
                spread = torch.sqrt(cov.diag()+1e-4)
                loss = F.mse_loss(pred, target.enc(y[ix])) + F.relu(1-spread).mean() + .01*off.square().sum()/len(spread)
            else:
                # Same architecture, data, steps and seeds, different objective.
                # Multi-positive contrastive loss avoids duplicate false negatives.
                sim = F.normalize(pred,dim=-1) @ F.normalize(model.enc(y[ix]),dim=-1).T / .1
                same = (y[ix,None,:] == y[ix][None,:,:]).all(-1)
                numerator = torch.logsumexp(sim.masked_fill(~same, -torch.inf),dim=1)
                loss = (torch.logsumexp(sim,dim=1)-numerator).mean()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 4)
            opt.step()
            if objective == "jepa":
                with torch.no_grad():
                    for q,p in zip(target.parameters(),model.parameters(),strict=True):
                        q.lerp_(p,.03)
            loss_value = float(loss.detach())
    model.eval()
    return model, loss_value


@torch.inference_mode()
def run_search(src, goal, model, budget):
    order = count()
    frontier = []
    visited = {src}
    target = model.enc(torch.tensor([encode(goal)]))[0] if model is not None else None

    def add(state, path):
        available = list(actions(state))
        if not available:
            return
        if model is None:
            scores = [float(len(path))]*len(available)
        else:
            act = torch.tensor([action_id(a) for a in available])
            z = model.enc(torch.tensor([encode(state)])).expand(len(act),-1)
            scores = ((1-F.cosine_similarity(model.step(z,act),target[None,:]))
                      + .025*len(path)).tolist()
        for move, score in zip(available,scores,strict=True):
            heapq.heappush(frontier,(score,next(order),state,path,move))

    add(src, ())
    used = 0
    while frontier and used < budget:
        _, _, state, path, move = heapq.heappop(frontier)
        nxt = apply(state, move)
        used += 1  # Duplicates are charged too. Successors are not used for ranking.
        path = path+(move,)
        if nxt == goal:
            return path, used
        if nxt not in visited:
            visited.add(nxt)
            add(nxt,path)
    return None, used


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, thing):
    path.write_text(json.dumps(thing,indent=2,sort_keys=True)+"\n")


def ast(x):
    return x if isinstance(x,str) else tuple(map(ast,x))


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("freeze","run"))
    parser.add_argument("--holdout",type=Path,default=Path("experiments/holdout.json"))
    parser.add_argument("--out",type=Path,default=Path("experiments/pilot.json"))
    parser.add_argument("--lean")
    args = parser.parse_args()
    if args.mode == "freeze":
        with args.holdout.open("x") as f:
            json.dump(dict(seed=9201, minimum_steps=3, test_nonzero_leaves=5,
                           rows=make_holdout()),f,indent=2)
            f.write("\n")
        return
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    raw = args.holdout.read_bytes()
    rows = [(ast(x),ast(y),d) for x,y,d in json.loads(raw)["rows"]]
    edges = train_edges()
    if not args.lean:
        parser.error("a pinned Lean binary is required to report accepted proofs")
    version = subprocess.check_output([args.lean,"--version"],text=True).strip()
    if f"version {VERSION}" not in version:
        raise RuntimeError(f"unexpected Lean: {version}")
    try:
        lean_output(args.lean, "theorem proof_0 : False := by sorry\n#print axioms proof_0",1)
    except RuntimeError as exc:
        if "unexpected axiom: sorryAx" not in str(exc):
            raise
    else:
        raise RuntimeError("failed sorryAx sentinel")
    # Check every single generated training transition, not just the evaluation proofs.
    training_src = blocks([certificate(i,x,y,[a]) for i,(x,a,y) in enumerate(edges)])
    print("verified training transitions",lean_output(args.lean,training_src,len(edges)),flush=True)
    reports = []
    for objective,seed in [("fixed",None),*((arm,s) for s in SEEDS for arm in ("jepa","contrastive"))]:
        t = time.perf_counter()
        model,loss = (None,None) if seed is None else train(edges,seed,objective)
        training_seconds = time.perf_counter()-t
        proofs, per_goal = [], []
        t = time.perf_counter()
        for i,(x,y,d) in enumerate(rows):
            path, used = run_search(x,y,model,max(BUDGETS))
            if path:
                proofs.append(certificate(i,x,y,path))
            per_goal.append(dict(id=i,min_steps=d,checks=used,path_length=None if path is None else len(path),
                                 solved=path is not None))
        search_seconds = time.perf_counter()-t
        source = blocks(proofs)
        if proofs:
            lean_output(args.lean,source,len(proofs))
            lean_output(args.lean,source,len(proofs))
            args.out.with_name(f"certificates-{objective}-{seed}.lean").write_text(source)
        if model is None:
            spread, rank = None, None
        else:
            with torch.no_grad():
                z=model.enc(torch.tensor([encode(x) for x,_,_ in rows]))
                centered=z-z.mean(0)
                spread=float(centered.std(0).mean()); rank=int(torch.linalg.matrix_rank(centered))
        report=dict(arm=objective,seed=seed,train_seconds=training_seconds,search_seconds=search_seconds,
                    training_last_batch_loss=loss,heldout_latent_std=spread,heldout_latent_rank=rank,
                    checked_proofs=len(proofs),proof_bundle_sha256=digest(source.encode()),
                    solved_by_budget={b:sum(r["solved"] and r["checks"]<=b for r in per_goal) for b in BUDGETS},
                    rows=per_goal)
        reports.append(report)
        print(objective,seed,report["solved_by_budget"],flush=True)
    write(args.out,dict(lean=version,torch=torch.__version__,train_edges=len(edges),
                       training_certificates_sha256=digest(training_src.encode()),
                       holdout_sha256=digest(raw),parameters=sum(p.numel() for p in World().parameters()),
                       evaluations=reports,
                       protocol=dict(seeds=SEEDS,epochs=EPOCHS,batch=BATCH,max_checks=max(BUDGETS))))


if __name__ == "__main__":
    main()
