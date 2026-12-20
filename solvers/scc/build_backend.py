"""Build the optional local CPython extension. No compilation occurs at import."""
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
from tempfile import TemporaryDirectory


def main():
    if sys.implementation.name != "cpython" or sys.version_info < (3, 10):
        raise SystemExit("Use CPython 3.10 or later")
    folder = Path(__file__).resolve().parent
    output = folder / ("_certfast" + sysconfig.get_config_var("EXT_SUFFIX"))
    include = sysconfig.get_paths()["include"]
    compiler = os.environ.get("CXX", "g++")
    with TemporaryDirectory(dir=folder) as directory:
        target = Path(directory) / output.name
        flags = ["-undefined", "dynamic_lookup"] if sys.platform == "darwin" else []
        cmd = [compiler, "-std=c++17", "-O3", "-Wall", "-Wextra", "-shared",
               "-fPIC", *flags, "-I" + include, str(folder / "certfast.cpp"),
               "-o", str(target)]
        try:
            subprocess.run(cmd, check=True)
            # Exercise the new build before replacing any prior extension.
            subprocess.run([sys.executable, "-EBS", "-c",
                            "import _certfast as c\n"
                            "a = c.certify(3, [(1,2,3),(1,2,-3)], False)\n"
                            "assert a['status'] == 'SAT' and a['coverage']['method'] == 'direct'\n"
                            "assert c.certify(3, [(1,2,3)], True) is None\n"
                            "assert c.certify(3, [(1,2)], True) is NotImplemented"],
                           cwd=directory, check=True)
            target.replace(output)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise SystemExit(f"Build failed. Check C++17 and CPython headers. {exc}") from exc
    print(f"Built and checked {output.name}. New solver instances use it in a fresh process.")


if __name__ == "__main__":
    main()
