"""Native-SCC. Certify 2-CNF equivalence before loading Native."""
import importlib.util
import sys
from threading import Lock
from time import perf_counter_ns

if __package__:
    from ._scc_common import ROOT, FIELDS, main, validate_fallback
    from .two_sat import decide_2sat
    from ._backend import Checker, decide_certified
else:
    from _scc_common import ROOT, FIELDS, main, validate_fallback
    from two_sat import decide_2sat
    from _backend import Checker, decide_certified


_IMPORT_LOCK = Lock()


def _snapshot(n, rows):
    """Detach mutable containers before the first checker. Copying is not atomic."""
    if type(n) is not int or n < 0:
        raise ValueError("Variable count must be a nonnegative integer")
    if type(rows) is not list and type(rows) is not tuple:
        raise ValueError("Expected a list or tuple of clauses")

    # Certification can handle larger inputs than Native's general engine.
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
    return owned if type(rows) is list else tuple(owned)


def _original_native(rewrite):
    # The archived loader uses bare imports and prepends two search paths.
    # Restore the caller's bindings, including any other copy of locklab.
    names = ("adapter", "variants", "inputs", "bounds", "locklab")
    with _IMPORT_LOCK:
        original_path = sys.path[:]
        prior = {name: sys.modules.pop(name) for name in names if name in sys.modules}
        try:
            path = ROOT / "solvers" / "fast.py"
            spec = importlib.util.spec_from_file_location("_original_native", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        finally:
            sys.path[:] = original_path
            for name in names:
                sys.modules.pop(name, None)
            sys.modules.update(prior)
    base = module.Adapter()
    return base if rewrite else module.Fast(base)


class NativeSCC:
    """Use Native's original Fast path, or Adapter with its optional rewrite."""

    @staticmethod
    def decide_2sat(n, rows):
        return decide_2sat(n, _snapshot(n, rows))

    @staticmethod
    def decide_certified(n, rows):
        return decide_certified(n, _snapshot(n, rows))

    def _decide_certified(self, n, rows):
        return self._checker.decide_certified(n, _snapshot(n, rows))

    def __init__(self, rewrite=False, *, backend="auto"):
        self._rewrite = rewrite
        self._original = None
        self._checker = Checker(backend)
        # Instance calls use this solver's backend. The static method above
        # also preserves the original Class.decide_certified(n, rows) API.
        self.decide_certified = self._decide_certified

    @property
    def backend(self):
        return self._checker.backend

    def solve(self, n, rows):
        start = perf_counter_ns()
        captured = _snapshot(n, rows)
        answer = self._checker.solve_certified(n, captured)
        if answer is None:
            validate_fallback(n, captured, 256)
            if self._original is None:
                self._original = _original_native(self._rewrite)
            return self._original.solve(n, captured)

        elapsed = perf_counter_ns() - start
        answer.update(dict.fromkeys(FIELDS, 0))
        answer.update(pre_us=elapsed // 1000, search_us=0, failed_nodes=0)
        if self._rewrite:
            answer.update(ns=elapsed, prep_ns=elapsed, merges=0)
        return answer


if __name__ == "__main__":
    main("Native-SCC", NativeSCC)
