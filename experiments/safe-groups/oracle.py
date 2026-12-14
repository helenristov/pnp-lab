"""Independent exact checker and certificate replay. Never used to choose a step."""
from collections import Counter
from itertools import combinations,product
from safe_groups import variables


def exact(clauses, domain):
    """Count all models by unit propagation and binary branching. Also keep one key."""
    def visit(f, available, partial):
        while f:
            shortest = min(f,key=len)
            if not shortest:
                return 0,None
            if len(shortest) > 1:
                counts = Counter(abs(x) for c in f for x in c)
                v = max(counts, key=counts.get)
                a,y = visit([(v,)]+f,available,partial.copy())
                b,z = visit([(-v,)]+f,available,partial.copy())
                return a+b, y if a else z
            lit = shortest[0]
            partial[abs(lit)] = int(lit>0)
            available = available - {abs(lit)}
            f = [tuple(x for x in c if x != -lit) if -lit in c else c
                 for c in f if lit not in c]
        return 1 << len(available), {**partial, **dict.fromkeys(available,0)}
    return visit(list(clauses),set(domain),{})


def validate_trace(clauses, reduction, cap):
    f = list(clauses)
    for step in reduction.steps:
        support = {abs(x) for x in step.values}
        assert 1 <= len(support) == len(step.values) <= cap
        assert support <= variables(f)
        touched = [c for c in f if any(abs(x) in support for x in c)]
        assert touched and tuple(touched) == step.removed
        if step.kind == 'fix':
            assert all(any(x in step.values for x in c) for c in touched)
        else:
            assert step.kind == 'defer' and len(support) == 1
            v, = step.values
            # Exhaustively check the local demand of each opposing pair.
            for c in touched:
                for d in touched:
                    if v in c and -v in d:
                        external = sorted(variables([c,d]) - {v})
                        for values in product((0,1),repeat=len(external)):
                            assignment = dict(zip(external,values))
                            assert any(assignment[abs(x)] == (x>0)
                                       for x in c+d if abs(x)!=v)
        f = [c for c in f if not any(abs(x) in support for x in c)]
    assert f == reduction.rest


def audit(n, clauses, reduction, cap, count, cache):
    validate_trace(clauses, reduction, cap)
    key = tuple(reduction.rest)
    if key not in cache:
        cache[key] = exact(key, variables(key))
    solutions, residual = cache[key]
    assert bool(solutions) == bool(count)
    if solutions:
        lifted = reduction.extend(residual)
        assert set(lifted) == set(range(1,n+1))
        assert all(any(lifted[abs(x)] == int(x>0) for x in c) for c in clauses)


def exhaustive_counts(n, f, limit):
    """Independent literal-to-clause bit masks. Enumerate all group sizes 1..limit."""
    masks = {i:0 for j in range(1,n+1) for i in (-j,j)}
    for row,clause in enumerate(f):
        for x in clause:
            masks[x] |= 1 << row
    vlist = sorted(variables(f))
    ans = []
    for size in range(1,limit+1):
        total = hits = 0
        for support in combinations(vlist,size):
            touched = 0
            for i in support:
                touched |= masks[i] | masks[-i]
            choices = [(masks[i], masks[-i]) for i in support]
            for vals in product(*choices):
                total += 1
                covered = 0
                for v in vals:
                    covered |= v
                if covered == touched:
                    hits += 1
        ans.append(dict(size=size, tested=total, autarkies=hits))
    return ans
