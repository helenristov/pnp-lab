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

    decide_2sat = staticmethod(decide_2sat)
    decide_certified = staticmethod(decide_certified)

    def __init__(self, rewrite=False, *, backend="auto"):
        self._rewrite = rewrite
        self._original = None
        self._checker = Checker(backend)
        # Instance calls use this solver's backend. The static method above
        # also preserves the original Class.decide_certified(n, rows) API.
        self.decide_certified = self._checker.decide_certified

    @property
    def backend(self):
        return self._checker.backend

    def solve(self, n, rows):
        start = perf_counter_ns()
        answer = self._checker.solve_certified(n, rows)
        if answer is None:
            validate_fallback(n, rows, 256)
            if self._original is None:
                self._original = _original_native(self._rewrite)
            return self._original.solve(n, rows)

        elapsed = perf_counter_ns() - start
        answer.update(dict.fromkeys(FIELDS, 0))
        answer.update(pre_us=elapsed // 1000, search_us=0, failed_nodes=0)
        if self._rewrite:
            answer.update(ns=elapsed, prep_ns=elapsed, merges=0)
        return answer


if __name__ == "__main__":
    main("Native-SCC", NativeSCC)
