"""Check backend selection for both CLIs and APIs with and without a local build."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

SCC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCC.parents[1]))
from solvers.scc._scc_common import read_dimacs
from solvers.scc.native_scc import NativeSCC
from solvers.scc.unified_scc import UnifiedSCC
from solvers.scc.tests.wider import stable


def call(folder, module, backend, filename="implication", decision=False):
    args = [sys.executable, "-BS", str(folder / (module + ".py")),
            str(SCC / "examples" / (filename + ".cnf")), "--json"]
    if decision:
        args.append("--decision-only")
    if backend:
        args.extend(["--backend", backend])
    return subprocess.run(args, text=True, capture_output=True)


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    with TemporaryDirectory() as tmp:
        # Test an unbuilt checkout without disturbing any installed extension.
        folder = Path(tmp)
        for path in SCC.glob("*.py"):
            shutil.copy2(path, folder)
        for cls, module in ((UnifiedSCC, "unified_scc"), (NativeSCC, "native_scc")):
            for b in (None, "auto", "python"):
                result = call(folder, module, b)
                assert result.returncode == 0 and json.loads(result.stdout)["status"] == "SAT"
            missing = call(folder, module, "cpp")
            assert missing.returncode and not missing.stdout and "build_backend.py" in missing.stderr
            # Keep the original static call usable.
            assert cls.decide_certified(3, [(1,2,3),(1,2,-3)]) == "SAT"
            try:
                cls(backend="invalid")
            except ValueError:
                pass
            else:
                raise AssertionError("Invalid backend accepted")
            auto, py, cpp = cls(), cls(backend="python"), cls(backend="cpp")
            assert (auto.backend, py.backend, cpp.backend) == ("cpp", "python", "cpp")
            assert cpp._checker._cpp and py._checker._cpp is None
            for fixture in ("implication", "chain16-strict", "forced"):
                n, rows = read_dimacs(SCC / "examples" / (fixture + ".cnf"))
                reference = stable(py.solve(n, rows))
                for solver, choice in ((cpp, "cpp"), (auto, None), (py, "python")):
                    assert stable(solver.solve(n, rows)) == reference
                    assert solver.decide_certified(n, rows) == reference["status"]
                    assert solver._original is None
                    for decision in (True, False):
                        out = call(SCC, module, choice, fixture, decision)
                        assert not out.returncode, out.stderr
                        expected = {"status": reference["status"]} if decision else reference
                        assert stable(json.loads(out.stdout)) == json.loads(json.dumps(expected))
            denied = call(SCC, module, "cpp", "uncertified", True)
            assert denied.returncode and not denied.stdout and "certified" in denied.stderr
            print(cls.__name__, "passed CLI and API selection with and without a local build.")
    # Check the historical rewrite argument and the Unified trace.
    assert NativeSCC(True, backend="cpp").decide_certified(3, [(1,2,3),(1,2,-3)]) == "SAT"
    assert UnifiedSCC(backend="cpp").solve(3, [(1,2,3),(1,2,-3)], trace=True)["trace"]
    print("Trace mode, optional rewrite and decision-only rejection passed.")


if __name__ == "__main__":
    main()
