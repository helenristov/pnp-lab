"""A cycle-flip repair for Tseitin formulas, as a DPR proof generator.

    python3 research-notes/repair-proofs/cycle_flip.py [--vertices 8,12,...] [--count 6]

The repair: in a Tseitin formula, flipping every edge variable around a cycle
K keeps every vertex parity, so it maps models to models (Buss & Thapen 2021,
Lemma 4.8). Hence an edge x1 of K can be committed to 0: a model with x1 = 1
is repaired by flipping K. In engine terms this is a group flip whose toggle
set is a cycle; the Native engine's flip check would accept it at once,
since the flipped clauses are clauses of the formula. What the engine lacks
is the proposal, and a way to log it in a PR checker, because a flip is a
substitution (SR) and dpr-trim checks assignment witnesses only.

Logging follows Buss & Thapen's Theorem 4.10. Contract paths through
degree-2 vertices of the residual graph to single "path edges" and pick a
shortest cycle K made of m paths. For each assignment alpha to K's edges that
sets x1 = 1 and is consistent along every path (2^(m-1) of them), add the
clause not-alpha with witness tau = alpha flipped: an SPR step, valid because
F restricted by alpha equals F restricted by tau. Shorten each to its first
literal per path (RUP), resolve the 2^(m-1) short clauses down to the unit
-x1 (RUP), and delete the intermediate clauses. Vertices of degree 1 are
peeled by unit propagation (RUP units), and the empty clause is RUP once a
vertex has all its edges fixed with the wrong parity.

This is a prototype of the rule, not a change to the C++ engine. Writes
cycle-flip.csv and cycle-flip-summary.md; every proof is checked by
check_dpr.py and dpr-trim.
"""
import argparse
import csv
import statistics
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def random_cubic(N, seed):
    """Edges (1-based variables) and charges of xor_scale.tseitin's graph for this seed."""
    import random
    rnd = random.Random(seed)
    while True:
        points = [v for v in range(N) for _ in range(3)]
        rnd.shuffle(points)
        edges = [tuple(sorted(points[k:k + 2])) for k in range(0, len(points), 2)]
        if any(a == b for a, b in edges) or len(set(edges)) < len(edges):
            continue
        adj = {v: [] for v in range(N)}
        for e, (a, b) in enumerate(edges, 1):
            adj[a].append(e)
            adj[b].append(e)
        seen, stack = {0}, [0]
        while stack:
            v = stack.pop()
            for e in adj[v]:
                for w in edges[e - 1]:
                    if w not in seen:
                        seen.add(w)
                        stack.append(w)
        if len(seen) == N:
            return edges, [1 if v == 0 else 0 for v in range(N)]


def tseitin_rows(edges, charge):
    N = len(charge)
    adj = defaultdict(list)
    for e, (a, b) in enumerate(edges, 1):
        adj[a].append(e)
        adj[b].append(e)
    rows = []
    for v in range(N):
        es = adj[v]
        for x in range(1 << len(es)):
            bits = [(x >> k) & 1 for k in range(len(es))]
            if sum(bits) % 2 != charge[v]:
                rows.append(tuple(e if bit == 0 else -e for e, bit in zip(es, bits)))
    return rows


class Prover:
    def __init__(self, edges, charge):
        self.edges = edges
        self.charge = charge
        self.adj = defaultdict(list)
        for e, (a, b) in enumerate(edges, 1):
            self.adj[a].append(e)
            self.adj[b].append(e)
        self.fixed = {}                  # edge -> 0/1
        self.lines = []
        self.stats = defaultdict(int)

    def emit(self, lits, witness=None):
        self.lines.append(" ".join(map(str, list(lits) + (list(witness) if witness else []) + [0])))

    def delete(self, lits):
        self.lines.append("d " + " ".join(map(str, list(lits) + [0])))

    def free(self, v):
        return [e for e in self.adj[v] if e not in self.fixed]

    def residual(self, v):
        """Charge of v minus the fixed edges at v."""
        return (self.charge[v] + sum(self.fixed[e] for e in self.adj[v] if e in self.fixed)) % 2

    def fix(self, e, val):
        self.fixed[e] = val
        self.emit([e if val else -e])

    def peel(self):
        """Unit propagation on leaves. Returns True if the empty clause was written."""
        changed = True
        while changed:
            changed = False
            for v in range(len(self.charge)):
                fr = self.free(v)
                if len(fr) == 1:
                    self.fix(fr[0], self.residual(v))
                    self.stats["peel units"] += 1
                    changed = True
                elif not fr and self.adj[v] and self.residual(v) == 1:
                    self.emit([])
                    return True
        return False

    def paths(self):
        """Paths of the residual graph between vertices of degree >= 3, through degree-2 vertices."""
        deg = {v: len(self.free(v)) for v in range(len(self.charge))}
        big = [v for v in deg if deg[v] >= 3]
        seen, out = set(), []
        for u in big:
            for e0 in self.free(u):
                if e0 in seen:
                    continue
                path, verts, cur, e = [], [u], u, e0
                while True:
                    path.append(e)
                    a, b = self.edges[e - 1]
                    nxt = b if a == cur else a
                    verts.append(nxt)
                    if deg[nxt] != 2:
                        break
                    e = next(f for f in self.free(nxt) if f != e)
                    cur = nxt
                seen.update(path)
                out.append(dict(ends=(u, nxt), edges=path, verts=verts))
        return big, out

    def shortest_cycle(self):
        """A shortest cycle, as a list of (path, forward) pairs, counted in paths."""
        big, ps = self.paths()
        if not big:                                    # only disjoint cycles remain
            v = next(v for v in range(len(self.charge)) if self.free(v))
            path, verts, cur, e = [], [v], v, self.free(v)[0]
            while True:
                path.append(e)
                a, b = self.edges[e - 1]
                nxt = b if a == cur else a
                verts.append(nxt)
                if nxt == v:
                    break
                e = next(f for f in self.free(nxt) if f != e)
                cur = nxt
            return [(dict(ends=(v, v), edges=path, verts=verts), True)]
        for p in ps:
            if p["ends"][0] == p["ends"][1]:
                return [(p, True)]
        inc = defaultdict(list)
        for i, p in enumerate(ps):
            inc[p["ends"][0]].append(i)
            inc[p["ends"][1]].append(i)
        best = None
        for root in big:
            dist, parent = {root: 0}, {root: None}
            q = deque([root])
            while q:
                u = q.popleft()
                for i in inc[u]:
                    a, b = ps[i]["ends"]
                    w = b if a == u else a
                    if parent[u] is not None and parent[u][0] == i:
                        continue
                    if w not in dist:
                        dist[w], parent[w] = dist[u] + 1, (i, u)
                        q.append(w)
                    else:
                        length = dist[u] + dist[w] + 1
                        if best is None or length < best[0]:
                            best = (length, root, u, w, i, dict(parent))
            if best and best[0] == 2:
                break
        length, root, u, w, i, parent = best

        def up(x):
            out = []
            while parent[x] is not None:
                j, y = parent[x]
                out.append((j, y, x))          # path j goes y -> x
                x = y
            return out
        left, right = up(u), up(w)
        lv = {y for _, y, _ in left} | {u}
        rv = {y for _, y, _ in right} | {w}
        if (lv & rv) - {root}:
            return None                        # not simple; caller falls back
        seq = [(j, y, x) for j, y, x in reversed(left)] + [(i, u, w)] + [(j, x, y) for j, y, x in right]
        cyc = []
        for j, frm, to in seq:
            p = ps[j]
            cyc.append((p, p["ends"][0] == frm and (p["ends"][1] == to or p["ends"][0] != p["ends"][1])))
        return cyc

    def assignments(self, p, forward, first):
        """The consistent assignment of a path's edges, traversed in this direction, with its first edge = first."""
        es = p["edges"] if forward else list(reversed(p["edges"]))
        vs = p["verts"] if forward else list(reversed(p["verts"]))
        vals = [first]
        for k in range(1, len(es)):
            w = vs[k]                          # internal vertex between es[k-1] and es[k]
            vals.append((vals[-1] + self.residual(w)) % 2)
        return list(zip(es, vals))

    def cycle_flip(self, cyc):
        m = len(cyc)
        firsts = []
        alphas = []
        for bits in range(1 << (m - 1)):
            alpha = []
            for k, (p, fwd) in enumerate(cyc):
                b = 1 if k == 0 else (bits >> (k - 1)) & 1
                part = self.assignments(p, fwd, b)
                alpha += part
                if bits == 0:
                    firsts.append(part[0][0])
            alphas.append(alpha)
        x1 = firsts[0]
        added = []
        for alpha in alphas:
            clause = [-e if v else e for e, v in alpha]          # not-alpha
            clause.sort(key=lambda l: (abs(l) != x1, abs(l)))   # pivot -x1 first
            self.emit(clause, clause)                             # witness tau = alpha flipped
            added.append(clause)
            self.stats["SPR lines"] += 1
        short = []
        for alpha in alphas:
            d = dict(alpha)
            c = [-x1] + [-f if d[f] else f for f in firsts[1:]]
            if len(alpha) > m:
                self.emit(c)
                added.append(c)
                self.stats["RUP shortenings"] += 1
            short.append(c)
        level = short
        while len(level[0]) > 1:                                  # resolve away the last literal
            nxt = {}
            for c in level:
                nxt.setdefault(tuple(c[:-1]), c[:-1])
            level = list(nxt.values())
            for c in level:
                self.emit(c)
                if len(c) > 1:
                    added.append(c)
                self.stats["RUP resolvents"] += 1
        for c in added:
            self.delete(c)
        self.fixed[x1] = 0
        self.stats["cycle flips"] += 1
        self.stats["max cycle paths"] = max(self.stats["max cycle paths"], m)
        self.stats["max cycle edges"] = max(self.stats["max cycle edges"], sum(len(p["edges"]) for p, _ in cyc))

    def prove(self):
        while True:
            if self.peel():
                return "\n".join(self.lines) + "\n"
            if len(self.fixed) == len(self.edges):
                raise RuntimeError("all edges fixed without a conflict")
            cyc = self.shortest_cycle()
            if cyc is None:
                raise RuntimeError("no simple shortest cycle found")
            self.cycle_flip(cyc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vertices", default="8,10,12,14,16,18,20,22,24,28,32,40,48,64,96,128")
    ap.add_argument("--count", type=int, default=6)
    args = ap.parse_args()
    from check_dpr import check
    from crosscheck import dpr_trim
    out = []
    for N in [int(x) for x in args.vertices.split(",")]:
        for i in range(args.count):
            edges, charge = random_cubic(N, 93000 + 100 * N + i)
            rows = tseitin_rows(edges, charge)
            n = len(edges)
            t = time.perf_counter()
            P = Prover(edges, charge)
            proof = P.prove()
            gen_s = time.perf_counter() - t
            adds = sum(1 for l in proof.splitlines() if l and not l.startswith("d"))
            ok, msg, counts = check(rows, proof)
            row = dict(vertices=N, n=n, graph=i, lines=adds, spr=counts["pr"] + counts["rat"], rup=counts["rup"],
                       cycle_flips=P.stats["cycle flips"], peel_units=P.stats["peel units"],
                       max_cycle_paths=P.stats["max cycle paths"], max_cycle_edges=P.stats["max cycle edges"],
                       check_dpr="VERIFIED" if ok else "REJECTED: " + msg, dpr_trim=dpr_trim(n, rows, proof),
                       gen_s=round(gen_s, 2))
            out.append(row)
            print(row, flush=True)
    keys = list(out[0])
    with open(HERE / "cycle-flip.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, keys)
        w.writeheader()
        w.writerows(out)
    text = ["# Cycle-flip repair on Tseitin formulas", "",
            "Same random cubic graphs and seeds as xor_scale.py --family tseitin. Lines count added",
            "lines (deletions excluded); medians per size. Generated by cycle_flip.py.", "",
            "| Vertices | Variables | Clauses | Proof lines | SPR lines | Cycle flips | Longest cycle (paths / edges) | Verified (both checkers) |",
            "|---:|---:|---:|---:|---:|---:|---|---:|"]
    for N in sorted({r["vertices"] for r in out}):
        rs = [r for r in out if r["vertices"] == N]
        med = lambda k: statistics.median(r[k] for r in rs)
        ver = sum(r["check_dpr"] == "VERIFIED" and r["dpr_trim"] == "VERIFIED" for r in rs)
        text.append(f"| {N} | {rs[0]['n']} | {8 * N // 2} | {med('lines'):.0f} | {med('spr'):.0f} | {med('cycle_flips'):.0f} | "
                    f"{max(r['max_cycle_paths'] for r in rs)} / {max(r['max_cycle_edges'] for r in rs)} | {ver} of {len(rs)} |")
    (HERE / "cycle-flip-summary.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text))


if __name__ == "__main__":
    main()
