"""Recover the 120 original formulae and earlier commitments from a pnp-lab checkout."""
import csv
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SNAPSHOT = "bf498686eb1c2b995107d9c859a18e7ace9a37a7"
BLOBS = {
    "results/runs.jsonl": "b89db67c0eeb6d0d2161eec151fce5a9481c6a5e",
    "results/audit.csv": "3d65166bff3e476aed3a929ea21be2176707ee88",
    "solver.py": "3104ff856358afd301c457d020298d0e1c4dc511",
}


def prepare(root):
    folder = root.resolve() / "experiments/branch-repair"
    for name, digest in BLOBS.items():
        data = (folder / name).read_bytes()
        assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == digest, name
    sys.path.insert(0, str(folder))
    from experiment import cases, digest
    from solver import restrict, Engine
    from collections import Counter
    output = []
    with (folder / "results/runs.jsonl").open() as runs:
        for line, (group, seed, n, ident, f) in zip(runs, cases(), strict=True):
            rec = json.loads(line)
            assert (rec["group"], rec["seed"], rec["n"], rec["id"], rec["sha256"]) == (
                group, seed, n, ident, digest(f))
            run = rec["repair2"]
            if run["status"] != "UNKNOWN":
                continue
            prefix = [t["values"] for t in run["trace"]]
            residual = f
            for w in prefix:
                residual = restrict(residual, set(w))
            engine = Engine(residual, Counter())
            assert engine.close() == set()
            for i in engine.vs:
                for t in (-i, i):
                    w = engine.close([t])
                    assert w and any(w.isdisjoint(c) for c in residual)
                    assert not engine.certifies(t, w, 2)
            output.append(dict(group=group, n=n, id=ident, sha256=digest(f), prefix=prefix, clauses=f))
    assert len(output) == 120
    b = "".join(json.dumps(o, separators=(",", ":")) + "\n" for o in output).encode("ascii")
    path = HERE / "inputs/stalls.jsonl"
    if path.exists():
        assert path.read_bytes() == b
    else:
        path.write_bytes(b)
    print(f"Verified {len(output)} original stalls from {SNAPSHOT}. Input SHA-256", hashlib.sha256(b).hexdigest())


if __name__ == "__main__":
    assert __debug__
    prepare(Path(sys.argv[1]))
