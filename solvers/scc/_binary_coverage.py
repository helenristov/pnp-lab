"""Certify the particular 2-CNF supplied by input rows and complementary triples.

For rows containing a triple, None means the binary candidate was too weak.
Only the original solver may answer in that case. Nothing is added to its input.
"""
from bisect import bisect_left
from itertools import groupby
from operator import itemgetter

if __package__:
    from .two_sat import decide_2sat, solve_if_2cnf
else:
    from two_sat import decide_2sat, solve_if_2cnf


def _parts(triple):
    a, b, c = triple
    return (((a, b), c), ((a, c), b), ((b, c), a))


def _candidate(n, rows):
    """Validate all rows and build B with deterministic original row numbers."""
    triples, records, candidates = [], [], []
    for number, row in enumerate(rows, 1):
        if not isinstance(row, (list, tuple)) or len(row) > 3:
            raise ValueError("Expected a list or tuple of at most three literals")
        if any(type(x) is not int or not 1 <= abs(x) <= n for x in row):
            raise ValueError("Invalid literal")
        ordered = tuple(sorted(row, key=abs))
        if any(abs(a) == abs(b) for a, b in zip(ordered, ordered[1:])):
            raise ValueError("Wider inputs require distinct variables in each clause")
        if len(ordered) < 3:
            candidates.append((ordered, [number]))
            continue
        triples.append(ordered)
        for pair, omitted in _parts(ordered):
            records.append((pair, abs(omitted), omitted < 0, number))

    # Both the retained signs and the omitted variable have to match.
    # Keep one justification even if many source pairs prove the same row.
    records.sort()
    for (pair, _), group in groupby(records, itemgetter(0, 1)):
        first = next(group)
        opposite = next((r for r in group if r[2] != first[2]), None)
        if opposite is not None:
            candidates.append((pair, sorted((first[3], opposite[3]))))

    # Prefer a copied input row over a two-parent derivation. Sorted arrays
    # keep worst-case costs independent of integer hash collisions.
    candidates.sort(key=lambda x: (x[0], len(x[1]), x[1]))
    clauses, sources = [], []
    for clause, parents in candidates:
        if not clauses or clause != clauses[-1]:
            clauses.append(clause)
            sources.append(parents)

    def present(pair):
        i = bisect_left(clauses, pair)
        return i < len(clauses) and clauses[i] == pair

    remaining = [t for t in triples if not any(present(p) for p, _ in _parts(t))]
    return clauses, sources, len(triples) - len(remaining), remaining


def _compact(clauses, remaining):
    """Index only labels needed in B or in a pending implication test."""
    labels = []
    for i in sorted(abs(x) for rows in (clauses, remaining) for row in rows for x in row):
        if not labels or labels[-1] != i:
            labels.append(i)

    def literal(x):
        i = 1 + bisect_left(labels, abs(x))
        return i if x > 0 else -i

    def convert(rows):
        return [tuple(literal(x) for x in row) for row in rows]

    return labels, convert(clauses), convert(remaining)


def solve_certified(n, rows, *, decision_only=False):
    """Return an SCC result on certified input, or None for the unchanged fallback."""
    answer = solve_if_2cnf(n, rows, decision_only=decision_only)
    if answer is not None:
        return answer

    clauses, sources, direct, remaining = _candidate(n, rows)
    labels, base, pending = _compact(clauses, remaining)
    count = len(labels)
    answer = solve_if_2cnf(count, base, decision_only=decision_only)
    checks = 0
    if answer["status"] == "SAT":
        # F implies B by construction. Check B implies each remaining triple.
        # A single countermodel rules out this candidate, not the input.
        for a, b, c in pending:
            checks += 1
            if decide_2sat(count, base + [(-a,), (-b,), (-c,)]) == "SAT":
                return None
    # If B is inconsistent, F is inconsistent as well. No extra checks needed.
    if decision_only:
        return answer

    if answer["status"] == "SAT":
        bits = bytearray(b"0") * n
        for label, bit in zip(labels, answer["key"]):
            bits[label - 1] = ord(bit)
        key = bits.decode("ascii")
        if not all(any((key[abs(x)-1] == "1") == (x > 0) for x in row) for row in rows):
            raise RuntimeError("Certified assignment failed the original input")
        answer["key"] = key
    else:
        cert = answer["two_sat"]["certificate"]
        if "variable" in cert:
            cert["variable"] = labels[cert["variable"] - 1]

    # Path and empty-clause indices refer to clauses. Each sources entry
    # refers back to one or two rows of the original formula, also one-based.
    answer["coverage"] = dict(
        method="implication" if remaining else "direct",
        direct=direct, uncovered=len(remaining), checks=checks,
        clauses=clauses, sources=sources)
    return answer


def decide_certified(n, rows):
    """Decide through SCC alone, without allocating a full n-bit assignment."""
    answer = solve_certified(n, rows, decision_only=True)
    if answer is None:
        raise ValueError("Binary coverage could not be certified. Use solve() for general search.")
    return answer["status"]
