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

    decide_2sat = staticmethod(decide_2sat)
    decide_certified = staticmethod(decide_certified)

    def __init__(self, *, backend="auto"):
        self._original = None
        self._checker = Checker(backend)
        # Instance calls use this solver's backend. The static method above
        # also preserves the original Class.decide_certified(n, rows) API.
        self.decide_certified = self._checker.decide_certified

    @property
    def backend(self):
        return self._checker.backend

    def solve(self, n, rows, *, trace=False):
        answer = self._checker.solve_certified(n, rows)
        if answer is None:
            validate_fallback(n, rows, 128)
            if self._original is None:
                self._original = _original_unified()
            return self._original.solve(n, rows, trace=trace)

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
