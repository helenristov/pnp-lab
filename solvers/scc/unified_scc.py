"""Unified-SCC. Certify 2-CNF equivalence before loading Unified."""
import importlib.util

if __package__:
    from ._scc_common import ROOT, FIELDS, main, validate_fallback
    from .two_sat import decide_2sat
    from ._backend import Checker, decide_certified
else:
    from _scc_common import ROOT, FIELDS, main, validate_fallback
    from two_sat import decide_2sat
    from _backend import Checker, decide_certified


def _snapshot(n, rows):
    """Detach mutable containers before the first checker. Copying is not atomic."""
    if type(n) is not int or n < 0:
        raise ValueError("Variable count must be a nonnegative integer")
    if type(rows) is not list and type(rows) is not tuple:
        raise ValueError("Expected a list or tuple of clauses")

    # Certification can handle larger inputs than Unified's general engine.
    # Apply the engine caps only after every available checker declines.
    owned = []
    for row in rows[:]:
        if type(row) is not list and type(row) is not tuple:
            raise ValueError("Expected a list or tuple for each clause")
        frozen = tuple(row[:4])
        if len(frozen) > 3:
            raise ValueError("Clauses must contain at most three literals")
        for literal in frozen:
            if type(literal) is not int:
                raise ValueError("Invalid literal")
        owned.append(frozen)
    return tuple(owned)


def _original_unified():
    # Both historical implementations contain a module named locklab.
    # Load this one by path and never bind it under that shared name.
    path = ROOT / "benchmarks" / "unified" / "locklab.py"
    spec = importlib.util.spec_from_file_location("_original_unified", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Solver()


class UnifiedSCC:
    """Use the original Unified combined policy on uncertified inputs."""

    @staticmethod
    def decide_2sat(n, rows):
        return decide_2sat(n, _snapshot(n, rows))

    @staticmethod
    def decide_certified(n, rows):
        return decide_certified(n, _snapshot(n, rows))

    def _decide_certified(self, n, rows):
        return self._checker.decide_certified(n, _snapshot(n, rows))

    def __init__(self, *, backend="auto"):
        self._original = None
        self._checker = Checker(backend)
        # Instance calls use this solver's backend. The static method above
        # also preserves the original Class.decide_certified(n, rows) API.
        self.decide_certified = self._decide_certified

    @property
    def backend(self):
        return self._checker.backend

    def solve(self, n, rows, *, trace=False):
        captured = _snapshot(n, rows)
        answer = self._checker.solve_certified(n, captured)
        if answer is None:
            validate_fallback(n, captured, 128)
            if self._original is None:
                self._original = _original_unified()
            return self._original.solve(n, captured, trace=trace)

        answer["work"] = dict.fromkeys(FIELDS, 0)
        if trace:
            info = answer["two_sat"]
            if "empty_clause" in info.get("certificate", {}):
                msg = "Empty clause in 2-CNF"
            else:
                msg = f"2-SAT implication graph with {info['components']} components"
            if "coverage" in answer:
                msg = f"Certified by {answer['coverage']['method']} coverage. " + msg
            answer["trace"] = [msg + ". No search required."]
        return answer


if __name__ == "__main__":
    main("Unified-SCC", UnifiedSCC)
