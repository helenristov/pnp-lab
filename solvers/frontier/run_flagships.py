"""Run the two flagship solvers on the formulas used by measure.py.

    python3 solvers/frontier/run_flagships.py [--quick] [--workers 6] [--timeout 10]

Linux or WSL with g++ is required: the fallback search engines compile on
first use. Each worker process builds both solvers once, solves a warm-up
input, then takes jobs. A call that exceeds the timeout is recorded as
TIMEOUT and its worker is replaced.

Checks on every answer:
  SAT    the key satisfies every original clause (check.py).
  UNSAT  compared with the frontier pipeline's checked verdict where it has
         one, and with the other flagship. A flagship UNSAT answer carries no
         proof, so where neither applies it is reported as unverified.

Writes results/flagships.csv and results/flagships-summary.md.
"""
import argparse
import csv
import statistics
import sys
import threading
import queue
from collections import defaultdict
from multiprocessing import Process, Pipe
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from measure import tasks, input_digest          # noqa: E402
from check import check            # noqa: E402

SOLVERS = ("Native-SCC", "Unified-SCC")


def worker(conn):
    sys.path.insert(0, str(ROOT / "solvers" / "scc"))
    from native_scc import NativeSCC
    from unified_scc import UnifiedSCC
    from scale import warm_up
    solvers = {"Native-SCC": NativeSCC(), "Unified-SCC": UnifiedSCC()}
    warm_up(solvers)              # builds every C++ engine variant before timing
    conn.send("ready")
    while True:
        job = conn.recv()
        if job is None:
            return
        name, n, rows = job
        t = perf_counter()
        try:
            answer = solvers[name].solve(n, [tuple(r) for r in rows])
            conn.send(("ok", answer["status"], answer.get("key"), perf_counter() - t))
        except ValueError as exc:
            conn.send(("not applicable", str(exc), None, perf_counter() - t))
        except Exception as exc:  # report, never hide, any other failure
            conn.send(("error", f"{type(exc).__name__}: {exc}", None, perf_counter() - t))


class Slot:
    def __init__(self):
        self.start()

    def start(self):
        self.conn, child = Pipe()
        self.proc = Process(target=worker, args=(child,), daemon=True)
        self.proc.start()
        if not self.conn.poll(600) or self.conn.recv() != "ready":
            raise RuntimeError("worker failed to build the solvers")

    def run(self, job, timeout):
        self.conn.send(job)
        if self.conn.poll(timeout):
            return self.conn.recv()
        self.proc.kill()
        self.proc.join()
        self.start()
        return ("timeout", "", None, timeout)

    def stop(self):
        self.conn.send(None)
        self.proc.join(5)


def indexed(rows):
    saved = {}
    for row in rows:
        key = (row["group"], row["family"], row["name"])
        if key in saved:
            raise ValueError(f"duplicate Frontier result: {key}")
        saved[key] = row
    return saved


def matched(saved, task):
    group, family, name, n, rows = task
    key = (group, family, name)
    row = saved.get(key)
    if row is None:
        return {}
    if (row["n"], row["m"], row.get("input_sha256")) != (
            str(n), str(len(rows)), input_digest(n, rows)):
        raise ValueError(f"Frontier input mismatch: {key}. Regenerate with measure.py")
    return row


def frontier_verdicts(name):
    path = HERE / "results" / f"{name}.csv"
    if not path.exists():
        return {}
    with path.open(newline="") as stream:
        return indexed(csv.DictReader(stream))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--timeout", type=float, default=10.0)
    args = ap.parse_args()

    work = tasks(args.quick)
    frontier = frontier_verdicts("quick" if args.quick else "runs")
    if len({t[:3] for t in work}) != len(work):
        raise ValueError("duplicate task identity")
    verified = [matched(frontier, task) for task in work]
    jobs = queue.Queue()
    for i, t in enumerate(work):
        for s in SOLVERS:
            jobs.put((i, s))
    results = {}
    lock = threading.Lock()
    done = [0]
    total = jobs.qsize()

    def drive():
        slot = Slot()
        while True:
            try:
                i, s = jobs.get_nowait()
            except queue.Empty:
                break
            _, _, _, n, rows = work[i]
            results[(i, s)] = slot.run((s, n, rows), args.timeout)
            with lock:
                done[0] += 1
                if done[0] % 500 == 0:
                    print(f"{done[0]} / {total} calls", flush=True)
        slot.stop()

    threads = [threading.Thread(target=drive) for _ in range(args.workers)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()

    rows_out = []
    for i, (group, family, name, n, rows) in enumerate(work):
        f = verified[i]
        row = dict(group=group, family=family, name=name, n=n, m=len(rows),
                   input_sha256=input_digest(n, rows), frontier=f.get("frontier", ""))
        statuses = {}
        for s in SOLVERS:
            kind, status, key, secs = results[(i, s)]
            if kind == "ok":
                verdict = status
                if status == "SAT":
                    try:
                        check(n, rows, dict(status="SAT", key=key))
                        if f.get("frontier") == "UNSAT":
                            raise ValueError(f"checked key contradicts saved proof: {name}")
                        note = "key checked"
                    except AssertionError as exc:
                        verdict, note = "WRONG", f"key fails: {exc}"
                elif status == "UNSAT":
                    if f.get("frontier") == "UNSAT":
                        note = "matches checked proof"
                    elif f.get("frontier") == "SAT":
                        verdict, note = "WRONG", "frontier has a checked model"
                    else:
                        note = "unverified"
                else:
                    verdict, note = "ERROR", f"status {status}"
            else:
                verdict, note = kind.upper(), status
            statuses[s] = verdict
            row[s] = verdict
            row[s + " note"] = note
            row[s + " ms"] = round(1000 * secs, 3)
        a, b = statuses.values()
        row["flagships agree"] = (a == b) if a in ("SAT", "UNSAT") and b in ("SAT", "UNSAT") else ""
        rows_out.append(row)

    out = HERE / "results"
    out.mkdir(exist_ok=True)
    stem = "flagships-quick" if args.quick else "flagships"
    with open(out / f"{stem}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)
    table = summarize(rows_out)
    (out / f"{stem}-summary.md").write_text(table + "\n", encoding="utf-8")
    print(table)


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["group"], r["family"])].append(r)
    head = ["Group", "Family", "Formulas", "Frontier decided"]
    for s in SOLVERS:
        head += [f"{s} SAT / UNSAT", f"{s} timeout / n.a. / error / wrong", f"{s} median ms"]
    head += ["Flagships disagree", "UNSAT backed by a checked proof"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for (g, fam), rs in groups.items():
        cells = [g, fam, str(len(rs)),
                 str(sum(r["frontier"] in ("SAT", "UNSAT") for r in rs))]
        for s in SOLVERS:
            c = lambda v: sum(r[s] == v for r in rs)
            solved = [r[s + " ms"] for r in rs if r[s] in ("SAT", "UNSAT")]
            med = f"{statistics.median(solved):.1f}" if solved else "-"
            cells += [f"{c('SAT')} / {c('UNSAT')}",
                      f"{c('TIMEOUT')} / {c('NOT APPLICABLE')} / {c('ERROR')} / {c('WRONG')}", med]
        cells.append(str(sum(r["flagships agree"] is False for r in rs)))
        unsat = [r for r in rs if "UNSAT" in (r[SOLVERS[0]], r[SOLVERS[1]])]
        cells.append(f"{sum(r['frontier'] == 'UNSAT' for r in unsat)} of {len(unsat)}")
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
