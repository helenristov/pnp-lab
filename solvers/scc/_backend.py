"""Choose the certificate checker per solver. General search is unchanged."""
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sysconfig

if __package__:
    from . import _binary_coverage as reference
else:
    import _binary_coverage as reference


@lru_cache(maxsize=1)
def _load_cpp():
    # Only load a local build for this interpreter. Never search site-packages.
    suffix = sysconfig.get_config_var("EXT_SUFFIX")
    if not suffix:
        raise ImportError("No CPython extension suffix")
    path = Path(__file__).with_name("_certfast" + suffix)
    spec = spec_from_file_location("_certfast", path)
    if not spec or not spec.loader or not path.is_file():
        raise ImportError("Local _certfast extension missing")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    if not callable(getattr(module, "certify", None)):
        raise ImportError("Incompatible _certfast extension")
    return module.certify


class Checker:
    """Use C++ for supported triples and Python for all other inputs."""

    def __init__(self, backend="auto"):
        if backend not in ("auto", "cpp", "python"):
            raise ValueError("Expected backend='auto', 'cpp' or 'python'")
        self._cpp = None
        if backend != "python":
            try:
                self._cpp = _load_cpp()
            except (ImportError, OSError) as exc:
                if backend == "cpp":
                    raise RuntimeError(
                        "C++ checker unavailable. Run python3 solvers/scc/build_backend.py "
                        "with the same interpreter, or select --backend python."
                    ) from exc
        self.backend = "cpp" if self._cpp is not None else "python"

    def solve_certified(self, n, rows, *, decision_only=False):
        if self._cpp is not None:
            result = self._cpp(n, rows, decision_only)
            if result is not NotImplemented:
                return result
        # Unsupported input still needs certification. Only None from a
        # checker permits the caller to fall back to its general engine.
        return reference.solve_certified(n, rows, decision_only=decision_only)

    def decide_certified(self, n, rows):
        result = self.solve_certified(n, rows, decision_only=True)
        if result is None:
            raise ValueError("Binary coverage could not be certified. Use solve() for general search.")
        return result["status"]


def decide_certified(n, rows):
    """Retain the original class-level convenience call."""
    return Checker().decide_certified(n, rows)
