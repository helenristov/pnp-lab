"""Readable reference P2. A None result means contradiction."""
from collections import defaultdict


class Propagator:
    def __init__(self, f):
        self.f = f
        self.active = sorted({abs(lit) for c in f for lit in c})
        self.units = [c[0] for c in f if len(c) == 1]
        self.by_false = defaultdict(list)
        self.invalid = () in f
        for clause in f:
            for t in clause:
                if len(clause) > 1:
                    self.by_false[-t].append([v for v in clause if v != t])

    def propagate(self, known, assumptions):
        if self.invalid:
            return None
        result = known.copy()
        stack = list(assumptions)
        while stack:
            t = stack.pop()
            if t in result:
                continue
            if -t in result:
                return None
            result.add(t)
            for rest in self.by_false[t]:
                if len(rest) == 1 or -rest[-1] in result:
                    stack.append(rest[0])
                elif -rest[0] in result:
                    stack.append(rest[1])
        return result

    def close(self, assumptions):
        w = self.propagate(set(), self.units + list(assumptions))
        while w is not None:
            for i in self.active:
                if i in w or -i in w:
                    continue
                if self.propagate(w, [-i]) is None:
                    w = self.propagate(w, [i])
                    break
                if self.propagate(w, [i]) is None:
                    w = self.propagate(w, [-i])
                    break
            else:
                return w
        return None
