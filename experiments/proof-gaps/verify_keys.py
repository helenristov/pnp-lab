"""Fast independent clause checks for the delivered keys and the extra pair control."""
from collections import Counter
import csv
from itertools import combinations, product
import json
from instances import OUT, inputs, uid, residual


def records(name):
    with (OUT / name).open(encoding="utf-8") as fp:
        for line in fp:
            yield json.loads(line)


def run():
    cases = {uid(c): c for c in inputs()}
    with (OUT / "ledger.csv").open(encoding="utf-8", newline="") as fp:
        ledger = list(csv.DictReader(fp))
    assert len(cases) == len(ledger) == 120
    assert [row["case"] for row in ledger] == list(cases)
    assert Counter((cases[r["case"]]["group"], r["final_status"]) for r in ledger) == {
        ("selected", "SAT"): 74, ("fresh", "SAT"): 42, ("fresh", "UNSAT"): 4}
    with (OUT / "41-Lock-Keys.csv").open(encoding="utf-8", newline="") as fp:
        rows = list(csv.DictReader(fp))
    assert len(rows)==41 and len(set(r["case"] for r in rows))==41
    assert rows == [r for r in ledger if cases[r["case"]]["group"] == "selected"
                    and r["cohort"] == "proof"]
    for r in ledger:
        c = cases[r['case']]
        assert c['sha256']==r['sha256']
        if r["final_status"] == "UNSAT":
            assert int(r["original_keys"]) == 0 and not r["key"] and not r["direct_key"]
            continue
        assert int(r["original_keys"]) > 0 and int(r["verified_clauses"]) == len(c["rows"])
        for name in ('key','direct_key'):
            key = r[name]
            assert len(key)==c['n'] and set(key)<=set('01')
            truth = {i if v=='1' else -i for i,v in enumerate(key,1)}
            assert all(not truth.isdisjoint(clause) for clause in c['rows'])
            assert all(set(w)<=truth for w in c['prefix'])
    print("Both methods passed every original clause on all 116 solvable locks, including the 41.")
    fixed = {r["case"] for r in rows if r["depth2_status"]=="SAT"}
    plain = {r["case"] for r in rows if r["pairs_before"]=="SAT"}
    assert (len(fixed),len(plain),len(fixed & plain),len(fixed | plain))==(22,30,15,37)
    assert sum(int(r['repair_then_pair_calls']) for r in rows)==74150
    assert sum(int(r['direct_calls']) for r in rows)==433
    probes = {r['case']:r for r in records("probes.jsonl")}
    for d in (1,2,3,4,6):
        assert {r['case'] for r in rows if probes[r['case']]['repair'+str(d)]['status']=='SAT'}==fixed
    stalls = {r['case'] for r in rows}-fixed
    diagnostics = [r for r in records("pairs.jsonl") if r["case"] in stalls]
    assert len(diagnostics)==19
    assert sum(bool(r["exact_pairs_uncovered"]) for r in diagnostics)==14
    assert sum(r["exact_pairs_uncovered"] for r in diagnostics)==164
    print("Verified overlap and comparison totals. The audit reports 164 valid partial trials on 14 locks.")
    for name in sorted(stalls):
        c=cases[name]
        trace = probes[name]['repair2']['trace']
        f=residual(dict(c,prefix=c["prefix"]+[t[2] for t in trace]))
        active = sorted({abs(t) for row in f for t in row})
        for i,j in combinations(active,2):
            for a,b in product((-i,i),(-j,j)):
                # Each two-bit assignment touches some clause that it leaves unsatisfied.
                assert any(((-a in clause) or (-b in clause)) and a not in clause and b not in clause
                           for clause in f)
    print("No two-dial autarky exists at any of the 19 new stalls.")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    run()
