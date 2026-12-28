"""Do LockLab's model repairs shorten search on pigeonhole formulas?

    python3 solvers/frontier/pigeonhole_repairs.py [--timeout 120] [--variants]

Linux or WSL with g++. PHP(h+1, h), "h + 1 pigeons in h holes", is always
unsatisfiable and needs exponentially long resolution proofs (Haken 1985),
but has short proofs once satisfiability-preserving repairs are allowed (PR
clauses, Heule, Kiesl & Biere 2017). Each pigeon's long clause is split into
3-clauses with auxiliary variables so the engines accept it.

Each engine is compiled with its repair budget ("fuel", 32 proof attempts per
formula in the released solvers) set to 0 (repairs off), 32, 1,024 and
32,768. Native is the engine behind Native-SCC (built as solvers/engine
builds it) and Unified the one behind Unified-SCC. Kissat runs as a
reference. A configuration stops at the first size that exceeds the limit.

Writes results/pigeonhole.csv and results/pigeonhole-summary.md.
"""
import argparse
import csv
import importlib.util
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from multiprocessing import Pipe, Process
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FUELS = (0, 32, 1024, 32768)
SIZES = {"Native": range(2, 12), "Unified": range(2, 9), "Kissat": range(2, 12)}
COUNTERS = ("nodes", "splits", "single_repairs", "block_repairs", "guarded_repairs",
            "proof_checks", "captured_keys", "symmetry_repairs", "symmetry_checks",
            "symmetries", "symmetry_seconds")


def pigeonhole_3cnf(h):
    """PHP(h+1, h) with each at-least-one clause split into 3-clauses."""
    p = h + 1
    x = lambda i, j: i * h + j + 1
    n = p * h
    rows = []
    for i in range(p):
        lits = [x(i, j) for j in range(h)]
        while len(lits) > 3:
            n += 1
            rows.append((lits[0], lits[1], n))
            lits = [-n] + lits[2:]
        rows.append(tuple(lits))
    rows += [(-x(i, j), -x(k, j)) for j in range(h) for i in range(p) for k in range(i + 1, p)]
    return n, rows


# Test-only variants (--variants). "everywhere" tries a repair at every
# search node, not only the root; "deep" lets each repair check split on up
# to 4 guard variables (released: 2) and refute up to 3 levels deep
# (released: 1). Answers are still checked: UNSAT is the only correct one.
VARIANTS = {
    "released": dict(fuel=32),
    "deep, root only": dict(fuel=1_000_000, deep=True),
    "everywhere": dict(fuel=1_000_000, everywhere=True),
    "everywhere + deep": dict(fuel=1_000_000, everywhere=True, deep=True),
    "symmetry": dict(fuel=32, symmetry=True),
}

# Test-only symmetry repair, tried at every search node. For an unassigned
# literal t it looks for a formula symmetry sigma that maps the current
# assignment s onto itself and with s and not-t, propagation forces
# sigma^-1(t). Then any model M of s with t false has sigma^-1(t) true, so
# sigma(M) is a model of s with t true, and t can be committed without
# losing every model. Symmetries come from symmetry.py, which checks each one.
SYM_GLOBALS = r"""
std::vector<std::vector<int>> SYMS, SYMS_INV;
Word SYM_COUNT=0, SYM_CHECKS=0;
"""
SYM_METHOD = r"""
    // Test-only symmetry repair. 1: committed a literal, -1: contradiction.
    int symmetry(State& s) {
        if(SYMS.empty()) return 0;
        std::vector<int> live;
        for(int k=0;k<(int)SYMS.size();++k) {
            const auto& p=SYMS[k]; bool ok=true;
            for(B a=s.k;a;a^=first(a)) {
                int v=low(a), w=p[v]>>1;
                if(!bool(s.k&bit(w)) || bool(s.v&bit(w))!=(bool(s.v&bit(v))^bool(p[v]&1))) {ok=false;break;}
            }
            if(ok) live.push_back(k);
        }
        if(live.empty()) return 0;
        for(B free=used&~s.k;free;free^=first(free)) {
            int x=low(free); B bx=bit(x);
            for(int val=0;val<2;++val) {
                State a=s; ++SYM_CHECKS;
                bool hit=!extend(a,bx,val?B(0):bx);     // assume the opposite of x=val
                for(int j=0;!hit && j<(int)live.size();++j) {
                    int c=SYMS_INV[live[j]][x], u=c>>1;  // sigma^-1(x=val) is u=val^(c&1)
                    hit=bool(a.k&bit(u)) && bool(a.v&bit(u))==bool(val^(c&1));
                }
                if(!hit) continue;
                ++SYM_COUNT;
                return extend(s,bx,val?bx:B(0)) ? 1 : -1;
            }
        }
        return 0;
    }
"""
SYM_EXPORTS = r"""
extern "C" void locklab_set_syms(int n,int count,const int* data) {
    SYMS.clear(); SYMS_INV.clear();
    for(int k=0;k<count;++k) {
        std::vector<int> p(data+k*n,data+(k+1)*n), q(n);
        for(int v=0;v<n;++v) q[p[v]>>1]=2*v+(p[v]&1);
        SYMS.push_back(p); SYMS_INV.push_back(q);
    }
}
extern "C" void locklab_sym_stats(std::uint64_t* out) {
    out[0]=SYM_COUNT; out[1]=SYM_CHECKS; SYM_COUNT=SYM_CHECKS=0;
}
"""



def patch(src, fuel, everywhere=False, deep=False, symmetry=False):
    def sub(old, new):
        nonlocal src
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    sub("int fuel=32;", f"int fuel={fuel};")
    if everywhere:
        sub("mode==COMBINED && root && fuel && try_repair(s,r)", "mode==COMBINED && fuel && try_repair(s,r)")
    if deep:
        sub("int code=repair(src,dst,s.k,b,2);", "int code=repair(src,dst,s.k,b,4);")
        sub("safe(input,target,dest.v,false,1)) return 1;", "safe(input,target,dest.v,false,3)) return 1;")
    if symmetry:
        sub("struct Engine {", SYM_GLOBALS + "struct Engine {")
        sub("    bool search(State s,int depth) {", SYM_METHOD + "    bool search(State s,int depth) {")
        sub("if(mode==COMBINED && root && fuel && try_repair(s,r)) continue;",
            "if(mode==COMBINED) { int y=symmetry(s); if(y<0) return false; if(y>0) continue; }\n"
            "            if(mode==COMBINED && root && fuel && try_repair(s,r)) continue;")
        src += SYM_EXPORTS
    return src


def with_symmetry(lib_for, solve, opts):
    """Wrap solve(n, rows) so each call first loads that formula's symmetries."""
    if not opts.get("symmetry"):
        return solve
    import ctypes as ct
    sys.path.insert(0, str(HERE))
    import symmetry as S

    def run(n, rows):
        syms, info = S.find(n, rows, time_limit=60, cap=2000)
        lib = lib_for(n)
        lib.locklab_set_syms.argtypes = [ct.c_int, ct.c_int, ct.POINTER(ct.c_int)]
        flat = (ct.c_int * max(1, n * len(syms)))(*[c for p in syms for c in p])
        lib.locklab_set_syms(n, len(syms), flat)
        a = solve(n, rows)
        out = (ct.c_uint64 * 2)()
        lib.locklab_sym_stats(out)
        a["work"] = dict(a["work"], symmetry_repairs=out[0], symmetry_checks=out[1],
                         symmetries=info["symmetries"], symmetry_seconds=round(info["seconds"], 3))
        return a
    return run


def build_native(opts):
    """Build Native as Native-SCC does (solvers/engine variants 'matched'), with fuel patched."""
    sys.path.insert(0, str(ROOT / "solvers" / "engine"))
    original = pathlib.Path.read_text

    def patched(self, *a, **k):
        text = original(self, *a, **k)
        if self.name == "locklab.cpp":
            text = patch(text, **opts)
        return text

    pathlib.Path.read_text = patched
    try:
        import adapter           # registers the 3 extra counters the 'matched' build reports
        import variants
        engine = variants.build("matched")
    finally:
        pathlib.Path.read_text = original
    return with_symmetry(lambda n: engine.lib, lambda n, rows: engine.solve(n, rows), opts)


def build_unified(opts):
    src = (ROOT / "benchmarks" / "unified" / "locklab.cpp").read_text()
    tmp = Path(tempfile.mkdtemp())
    (tmp / "locklab.cpp").write_text(patch(src, **opts))
    spec = importlib.util.spec_from_file_location("unified_engine", ROOT / "benchmarks" / "unified" / "locklab.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.HOME = tmp
    solver = mod.Solver()

    def lib_for(n):
        if (n > 64) not in solver.libs:
            solver.libs[True] = solver.compile(True)
        return solver.libs[n > 64]
    return with_symmetry(lib_for, lambda n, rows: solver.solve(n, rows), opts)


def kissat(n, rows):
    with tempfile.NamedTemporaryFile("w", suffix=".cnf", delete=False) as fh:
        fh.write(f"p cnf {n} {len(rows)}\n")
        fh.writelines(" ".join(map(str, r)) + " 0\n" for r in rows)
    try:
        out = subprocess.run(["kissat", fh.name], capture_output=True, text=True).stdout
    finally:
        Path(fh.name).unlink()
    status = "UNSAT" if "s UNSATISFIABLE" in out else "SAT" if "s SATISFIABLE" in out else "?"
    m = re.search(r"^c conflicts:\s+(\d+)", out, re.M)
    return dict(status=status, work=dict(nodes=int(m.group(1)) if m else ""))


def worker(engine, opts, conn):
    solve = {"Native": lambda: build_native(opts), "Unified": lambda: build_unified(opts),
             "Kissat": lambda: kissat}[engine]()
    conn.send("ready")
    for h in SIZES[engine]:
        n, rows = pigeonhole_3cnf(h)
        t = perf_counter()
        a = solve(n, rows)
        conn.send(dict(h=h, n=n, m=len(rows), status=a["status"], seconds=perf_counter() - t,
                       **{c: a["work"].get(c, "") for c in COUNTERS}))
    conn.send(None)


def drive(engine, fuel, timeout, out):
    conn, child = Pipe()
    opts = VARIANTS[fuel] if fuel in VARIANTS else dict(fuel=fuel)
    proc = Process(target=worker, args=(engine, opts, child), daemon=True)
    proc.start()
    if not conn.poll(600) or conn.recv() != "ready":
        raise RuntimeError(f"{engine} build failed")
    for h in SIZES[engine]:
        if not conn.poll(timeout):
            proc.kill()
            out.append(dict(engine=engine, fuel=fuel, h=h, status="TIMEOUT", seconds=timeout))
            return
        r = conn.recv()
        if r is None:
            break
        out.append(dict(engine=engine, fuel=fuel, **r))
    proc.join(5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--variants", action="store_true", help="test-only repair variants")
    args = ap.parse_args()
    if args.variants:
        configs = [(e, v) for e in ("Native", "Unified") for v in VARIANTS]
    else:
        configs = [(e, f) for e in ("Native", "Unified") for f in FUELS] + [("Kissat", "")]
    stem = "pigeonhole-variants" if args.variants else "pigeonhole"
    results, threads = [], []
    for e, f in configs:
        out = []
        results.append(out)
        threads.append(threading.Thread(target=drive, args=(e, f, args.timeout, out)))
    for i in range(0, len(threads), 5):           # at most five builds and runs at once
        batch = threads[i:i + 5]
        for t in batch:
            t.start()
        for t in batch:
            t.join()
    rows = [r for out in results for r in out]
    bad = [r for r in rows if r["status"] not in ("UNSAT", "TIMEOUT")]
    fields = ["engine", "fuel", "h", "n", "m", "status", "seconds", *COUNTERS]
    with open(HERE / "results" / f"{stem}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    lines = [f"Answers other than UNSAT or TIMEOUT: {len(bad)}. Limit {args.timeout:g} s per formula.", "",
             "| Engine | Fuel or variant | Holes | Variables | Nodes (Kissat: conflicts) | Repairs (single / block / guarded) | Repair proof checks | Seconds |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        rep = "" if r["engine"] == "Kissat" or r["status"] == "TIMEOUT" else \
            f"{r['single_repairs']} / {r['block_repairs']} / {r['guarded_repairs']}"
        nodes = r.get("nodes", "") if r["status"] != "TIMEOUT" else "timeout"
        lines.append(f"| {r['engine']} | {r['fuel']} | {r['h']} | {r.get('n', '')} | {nodes} | {rep} | "
                     f"{r.get('proof_checks', '')} | {r['seconds']:.3f} |")
    text = "\n".join(lines)
    (HERE / "results" / f"{stem}-summary.md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
