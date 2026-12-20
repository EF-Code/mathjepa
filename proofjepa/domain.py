"""Finite first pilot: syntactic Nat-addition states, not general Lean goals."""
from collections import deque
from itertools import count
import random

VARS = "abcd"
RULES = ("swap", "assoc_r", "assoc_l", "zero_l", "zero_r")
TOKENS = {x: i+1 for i, x in enumerate(("+", "0", *VARS))}
WIDTH = 15
DEPTH = 5


def pair(a, b):
    return a, b


def text(t):
    return t if isinstance(t, str) else f"({text(t[0])} + {text(t[1])})"


def preorder(t):
    if isinstance(t, str):
        return [TOKENS[t]]
    return [TOKENS["+"]] + preorder(t[0]) + preorder(t[1])


def encode(t):
    x = preorder(t)
    if len(x) > WIDTH:
        raise ValueError("state exceeds pilot context")
    return x + [0]*(WIDTH-len(x))


def at(t, path):
    for i in path:
        t = t[i]
    return t


def replace(t, path, u):
    if not path:
        return u
    i, *sub = path
    return (replace(t[0], sub, u), t[1]) if i == 0 else (t[0], replace(t[1], sub, u))


def local(t, rule):
    if isinstance(t, str):
        return None
    a, b = t
    if rule == "swap":
        return b, a
    if rule == "assoc_r" and isinstance(a, tuple):
        return a[0], (a[1], b)
    if rule == "assoc_l" and isinstance(b, tuple):
        return (a, b[0]), b[1]
    if rule == "zero_l" and a == "0":
        return b
    if rule == "zero_r" and b == "0":
        return a
    return None


def paths(t, path=()):
    if isinstance(t, tuple):
        yield path
        for i, u in enumerate(t):
            yield from paths(u, path+(i,))


def apply(t, action):
    path, rule = action
    u = local(at(t, path), rule)
    if u is None:
        raise ValueError("invalid tactic")
    return replace(t, path, u)


def actions(t):
    for path in paths(t):
        selected = at(t, path)
        for rule in RULES:
            nxt = local(selected, rule)
            if nxt is not None and nxt != selected:
                yield path, rule


def action_id(action):
    path, rule = action
    idx = 1
    for i in path:
        idx = idx*2+i
    if len(path) > DEPTH:
        raise ValueError("action exceeds pilot context")
    return (idx-1)*len(RULES)+RULES.index(rule)


N_ACTIONS = (2**(DEPTH+1)-1)*len(RULES)


def shape(leaves, rng):
    if len(leaves) == 1:
        return leaves[0]
    i = rng.randrange(1, len(leaves))
    return pair(shape(leaves[:i], rng), shape(leaves[i:], rng))


def random_pair(n, rng):
    seq = [rng.choice(VARS) for _ in range(n)]
    other = seq.copy()
    rng.shuffle(other)
    # A removable zero is present in some inputs, never introduced by search.
    if rng.random() < 0.55:
        seq.insert(rng.randrange(len(seq)+1), "0")
    return shape(seq, rng), shape(other, rng)


def distance(src, goal, cap=10000):
    queue = deque([(src, 0)])
    seen = {src}
    while queue and len(seen) < cap:
        t, d = queue.popleft()
        if t == goal:
            return d
        for action in actions(t):
            nxt = apply(t, action)
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, d+1))
    return None


def make_holdout(n=24, seed=9201):
    rng = random.Random(seed)
    seen, rows = set(), []
    for _ in range(5000):
        a, b = random_pair(5, rng)
        key = frozenset((a,b))
        if key in seen:
            continue
        seen.add(key)
        d = distance(a, b)
        if d is not None and d >= 3:
            rows.append((a,b,d))
        if len(rows) == n:
            return rows
    raise RuntimeError("failed to freeze requested cohort")


def train_edges(n=1800, seed=1401):
    rng = random.Random(seed)
    edges = {}
    for step in count():
        if step == 20000:
            raise RuntimeError("training inventory too small")
        t, _ = random_pair(rng.choice((3, 4)), rng)
        for _ in range(rng.randrange(3)):
            options = list(actions(t))
            if options:
                t = apply(t, rng.choice(options))
        for move in actions(t):
            nxt = apply(t, move)
            edges[(t, move)] = nxt
            if len(edges) >= n:
                return [(u, act, v) for (u,act),v in edges.items()]


def lean_step(t, act):
    path, rule = act
    u = at(t, path)
    lhs, rhs = map(text, u)
    raw = {
        "swap": f"Nat.add_comm {lhs} {rhs}",
        "assoc_r":f"Nat.add_assoc {text(u[0][0])} {text(u[0][1])} {rhs}" if rule == "assoc_r" else "",
        "assoc_l":f"(Nat.add_assoc {lhs} {text(u[1][0])} {text(u[1][1])}).symm" if rule == "assoc_l" else "",
        "zero_l":f"Nat.zero_add {rhs}", "zero_r":f"Nat.add_zero {lhs}",
    }[rule]
    # Lift the exact local proof through its surrounding expression.
    if path:
        context = text(replace(t, path, "hole"))
        return f"congrArg (fun hole : Nat => {context}) ({raw})"
    return raw


def certificate(n, src, goal, moves):
    body = [f"theorem proof_{n} (a b c d : Nat) : {text(src)} = {text(goal)} := by", "  calc"]
    t = src
    for j, act in enumerate(moves):
        nxt = apply(t, act)
        body.append(f"    {text(t) if j == 0 else '_'} = {text(nxt)} := {lean_step(t, act)}")
        t = nxt
    if t != goal or not moves:
        raise ValueError("path must reach exact goal")
    return "\n".join((*body,f"#print axioms proof_{n}"))
