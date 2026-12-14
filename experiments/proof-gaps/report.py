"""Build the row-level ledger, verify all 41 keys, and print comparison tables."""
import csv
import json
from collections import Counter
from examine import read, records
from instances import uid, OUT, check_key, residual, simplify, DEPTHS

def signed(t):
    return f"{abs(t)}={int(t>0)}"


def fields(c, e, r, a, control, p, pair):
    name = uid(c)
    assert all(o["case"] == name for o in (e,r,a,control,p))
    proven = r["repair2"]
    choices = p["hybrid"]
    if choices["status"] == "SAT":
        assert len(choices["key"]) == c["n"] and check_key(choices["key"], c["rows"])
    else:
        assert choices["status"] == "UNSAT" and not control["original"]
    if "after" in a:
        assert pair and pair["first_full"] == [*choices["seeds"],choices["key"]]
        f = residual(c)
        for step in proven["trace"]:
            f = simplify(f,set(step[2]))
        for seed, j, key, broken in pair["rejected"]:
            assert check_key(key, c["rows"])
            assert not check_key(broken, c["rows"]) and not check_key(broken,[f[j-1]])
    return dict(case=name, cohort=e["kind"], n=c["n"], sample=c["id"], sha256=c["sha256"],
        original_keys=control["original"], at_first_stall=e["models"], earlier_steps=len(c["prefix"]),
        eligible_blocks=len(e["candidates"]), forced_dials=len(e["forced"]),
        minimum_depth=min(a["depths"].values(),default=""),
        first_move=signed(proven["trace"][0][1]) if proven["trace"] else "",
        depth2_status=proven["status"], moves=len(proven["trace"]),
        after_repair_keys=a.get("after",{}).get("models",""),
        next_eligible_blocks=len(a["after"]["candidates"]) if "after" in a else "",
        pairs_before=p["plain"]["status"],
        final_pair=" ".join(map(signed,choices.get("seeds") or [])),
        pairs_tried=choices["trials"], final_status=choices["status"], key=choices["key"] or "",
        verified_clauses=len(c["rows"]) if choices["key"] else "",
        repair_then_pair_calls=proven["calls"]+choices["trials"],
        direct_calls=control["unlimited"]["calls"], direct_peak_depth=control["unlimited"]["peak"],
        direct_key=control["unlimited"]["key"] or "")


def save(name, rows):
    with (OUT / name).open("w", newline="",encoding="utf8") as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def report():
    pair = {p["case"]:p for p in read("pairs.jsonl")}
    data = [(c,e,r,a,z,p,pair.get(e["case"])) for (c,e,r,a),z,p in
            zip(records(),read("controls.jsonl"),read("pair_search.jsonl"),strict=True)]
    ledger = [fields(*v) for v in data]
    main = [r for r in ledger if r["case"].startswith("selected") and r["cohort"] == "proof"]
    assert len(ledger)==120 and len(main)==41 and all(r["key"] for r in main)
    assert sum(bool(v["key"]) for v in ledger)==116
    save("ledger.csv",ledger)
    save("41-Lock-Keys.csv",main)
    for group in ("selected","fresh"):
        cohort = [v for v in data if v[0]["group"]==group]
        cases = [v for v in cohort if v[1]["kind"]=="proof"]
        print(group.upper(),len(cohort),"old stalls",Counter(v[1]["kind"] for v in cohort))
        print("Final results",Counter(v[5]["hybrid"]["status"] for v in cohort))
        print("At least one forced seed",sum(bool(v[1]["forced"]) for v in cases))
        print("At least one optional seed",sum(any(not x["forced"] for x in v[1]["candidates"]) for v in cases))
        print("All valid blocks by minimum proof depth", sorted(Counter(d for v in cases for d in v[3]["depths"].values()).items()))
        print("group depth first_move solved repair_calls forced_only_solved direct_solved")
        for d in DEPTHS:
            rs = [v[2][f"repair{d}"] for v in cases]
            print(group,d,sum(bool(t["trace"]) for t in rs),sum(t["status"]=="SAT" for t in rs),
                  sum(t["calls"] for t in rs), sum(v[2][f"force{d}"]["status"]=="SAT" for v in cases),
                  sum(v[2][f"direct{d}"]["status"]=="SAT" for v in cases))
        stalls = [v for v in cases if v[6]]
        print("After depth 2",Counter(v[3]["after"]["kind"] for v in stalls))
        print("Concrete counterexamples",sum(len(v[6]["rejected"]) for v in stalls))
        print("Pair trials in full diagnostic",sum(v[6]["tried"] for v in stalls),
              "covering all clauses",sum(v[6]["complete"] for v in stalls))
        print("Pairs before repairs among later stalls",sum(v[5]["plain"]["status"]=="SAT" for v in stalls))
        print("Method, completed, total P2 calls")
        for label, pick in (
            ("Pairs on original",lambda v:v[5]["raw"]),
            ("Pairs from stall",lambda v:v[5]["plain"]),
            ("After repairs, then pairs",lambda v:dict(status=v[5]["hybrid"]["status"],
                calls=v[5]["hybrid"]["trials"]+v[2]["repair2"]["calls"])),
            ("Direct with depth 6",lambda v:v[2]["direct6"]),
            ("Repair then direct depth 6",lambda v:v[3]["hybrid"]["6"]),
            ("Direct no cap from stall",lambda v:v[4]["unlimited"]),
            ("Direct no cap on original",lambda v:v[4]["raw"])):
            row=[pick(v) for v in cases]
            print(label,sum(t["status"]=="SAT" for t in row),sum(t.get("trials",t.get("calls")) for t in row))
        print()


if __name__ == "__main__":
    if not __debug__:raise SystemExit("Run without -O.")
    report()
