"""Combine safe reductions and optionally call the older probe on the remainder."""
from pathlib import Path
from safe_groups import read_cnf, variables, verify, bit_string
from boundary import reduce_all, lift
from parity import project
import argparse
import json


def solve(n, clauses, cap=5, budget=None):
    projection = project(n,clauses)
    tables,reduction = reduce_all(n,projection.rest,cap)
    active = sorted(variables(reduction.rest))
    status = 'UNKNOWN' if reduction.rest else 'SAT'
    answer = {}
    probe_stats = None
    if reduction.rest and budget is not None:
        from probe import probe
        index = {v:i+1 for i,v in enumerate(active)}
        f = [tuple(index[abs(v)]*(1 if v>0 else -1) for v in c)
             for c in reduction.rest]
        status,bits,panels,cases,_ = probe(len(active),f,budget)
        probe_stats = dict(budget=budget,groups=panels,cases=cases)
        if status=='SAT':
            answer = {v:(bits>>i)&1 for i,v in enumerate(active)}
    key = None
    if status=='SAT':
        full = projection.lift(lift(tables,reduction.extend(answer)))
        if not verify(clauses,full):
            raise AssertionError("Final key verification failed.")
        key = bit_string(n,full)
    return dict(n=n, clauses=len(clauses), xor_detected=projection.equations,
                xor_removed=len(projection.removed), xor_private=len(projection.private),
                xor_rank=len(projection.basis), xor_boundary=len(projection.outside),
                tables=len(tables), table_removed=sum(len(t.removed) for t in tables),
                groups=len(reduction.steps), group_nodes=reduction.nodes,
                residual_variables=len(active), residual_clauses=len(reduction.rest),
                probe=probe_stats,status=status,key=key)


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file",type=Path)
    cli.add_argument("--cap",type=int,default=5)
    cli.add_argument("--probe",type=int,help="Optional note 03 budget for the residual clauses")
    args=cli.parse_args()
    print(json.dumps(solve(*read_cnf(args.file),args.cap,args.probe),indent=2))
