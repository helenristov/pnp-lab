"""Unified-SCC. Route pure 2-CNF to the graph check before loading Unified."""
import importlib.util

if __package__:
    from ._scc_common import ROOT, FIELDS, main, validate_wider
    from .two_sat import decide_2sat, solve_if_2cnf
else:
    from _scc_common import ROOT, FIELDS, main, validate_wider
    from two_sat import decide_2sat, solve_if_2cnf


def _original_unified():
    # Both historical implementations contain a module named locklab.
    # Load this one by path and never bind it under that shared name.
    path = ROOT / "benchmarks" / "unified" / "locklab.py"
    spec = importlib.util.spec_from_file_location("_original_unified", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Solver()


class UnifiedSCC:
    """Use the original Unified combined policy on wider inputs."""

    decide_2sat = staticmethod(decide_2sat)

    def __init__(self):
        self._original = None

    def solve(self, n, rows, *, trace=False):
        answer = solve_if_2cnf(n, rows)
        if answer is None:
            validate_wider(n, rows, 128)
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
            answer["trace"] = [msg + ". No search required."]
        return answer


if __name__ == "__main__":
    main("Unified-SCC", UnifiedSCC())
