"""Decide pure 2-CNF by iterative Kosaraju before either general solver runs.

Literal IDs are adjacent (positive, negative), so negation flips the low bit.
Clause numbers in UNSAT evidence are one-based indices in the original input.
"""
from bisect import bisect_left


def _components(graph, reverse):
    """Return SCC numbers in source-to-sink order, and the component count."""
    seen = bytearray(len(graph))
    finish = []
    for root in range(len(graph)):
        if seen[root]:
            continue
        seen[root] = 1
        stack = [(root, iter(graph[root]))]
        while stack:
            u, edges = stack[-1]
            edge = next(edges, None)
            if edge is None:
                finish.append(u)
                stack.pop()
            elif not seen[edge[0]]:
                v = edge[0]
                seen[v] = 1
                stack.append((v, iter(graph[v])))

    component = [-1] * len(graph)
    count = 0
    for root in reversed(finish):
        if component[root] != -1:
            continue
        component[root] = count
        todo = [root]
        while todo:
            for v in reverse[todo.pop()]:
                if component[v] == -1:
                    component[v] = count
                    todo.append(v)
        count += 1
    return component, count


def _path(graph, start, end):
    """Recover a path as a list of input clause numbers."""
    parent = [None] * len(graph)
    parent[start] = (start, 0)
    todo = [start]
    while todo and parent[end] is None:
        u = todo.pop()
        for v, number in graph[u]:
            if parent[v] is None:
                parent[v] = (u, number)
                todo.append(v)
    if parent[end] is None:
        raise RuntimeError("Missing path inside a strongly connected component")
    path = []
    while end != start:
        end, number = parent[end]
        path.append(number)
    path.reverse()
    return path


def _labels(n, rows):
    # Dense indexing when n is small. Otherwise avoid a header-sized graph.
    # Sorting and binary search give deterministic worst-case bounds.
    m = len(rows)
    if n <= m * m.bit_length():
        return None
    labels = []
    for i in sorted(abs(x) for row in rows for x in row):
        if not labels or labels[-1] != i:
            labels.append(i)
    return labels


def solve_if_2cnf(n, rows, *, decision_only=False):
    """Return None for wider inputs. Validate the entire 2-CNF before deciding."""
    if type(n) is not int or n < 0:
        raise ValueError("Variable count must be a nonnegative integer")
    if not isinstance(rows, (tuple, list)):
        raise ValueError("Supply a reusable list or tuple of clauses")
    empty = None
    for number, row in enumerate(rows, 1):
        if not isinstance(row, (tuple, list)):
            raise ValueError("A clause must be a tuple or list")
        if len(row) > 2:
            return None
        if not row and empty is None:
            empty = number
        for x in row:
            if type(x) is not int or not 1 <= abs(x) <= n:
                raise ValueError("Invalid literal")

    details = dict(algorithm="2-SAT", vertices=0, edges=0, components=0)
    if empty is not None:
        details["certificate"] = {"empty_clause": empty}
        return dict(status="UNSAT", key=None, two_sat=details)

    labels = _labels(n, rows)
    size = n if labels is None else len(labels)
    graph = [[] for _ in range(2 * size)]
    reverse = [[] for _ in range(2 * size)]

    def vertex(x):
        i = abs(x)-1 if labels is None else bisect_left(labels, abs(x))
        return 2*i + (x < 0)

    def add(u, v, number):
        graph[u].append((v, number))
        reverse[v].append(u)

    for number, row in enumerate(rows, 1):
        x, y = vertex(row[0]), vertex(row[-1])
        add(x ^ 1, y, number)
        if x != y:
            add(y ^ 1, x, number)

    component, count = _components(graph, reverse)
    details.update(vertices=len(graph), edges=sum(map(len, graph)), components=count)
    for i in range(size):
        pos, neg = 2*i, 2*i+1
        if component[pos] == component[neg]:
            if not decision_only:
                details["certificate"] = dict(
                    variable=i+1 if labels is None else labels[i],
                    to_negative=_path(graph, pos, neg),
                    to_positive=_path(graph, neg, pos))
            return dict(status="UNSAT", key=None, two_sat=details)

    key = None
    if not decision_only:
        bits = bytearray(b"0") * n
        for i in range(size):
            if component[2*i] > component[2*i+1]:
                bits[i if labels is None else labels[i]-1] = ord("1")
        key = bits.decode("ascii")
        if not all(any((key[abs(x)-1] == "1") == (x > 0) for x in row) for row in rows):
            raise RuntimeError("SCC assignment did not satisfy the input")
    return dict(status="SAT", key=key, two_sat=details)


def decide_2sat(n, rows):
    """Return SAT or UNSAT without constructing a full n-bit assignment."""
    result = solve_if_2cnf(n, rows, decision_only=True)
    if result is None:
        raise ValueError("This decision-only method requires clauses of width at most two")
    return result["status"]
