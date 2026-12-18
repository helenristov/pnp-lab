"""Experiment only: existing probe-width option in the existing sparse mode."""
from fast import *
def candidate():
    # Compile from a temporary source tree without modifying the baseline.
    import variants,shutil
    base=variants.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        dst=Path(tmp)/'engine'
        shutil.copytree(base,dst)
        cpp=dst/'solver/locklab.cpp'
        p=dst/'legacy/pairpass.py'
        src=cpp.read_text()
        for before,after in [('int fuel=32;','int inner=1; int fuel=32;'),('IMPROVED && !root && mode==COMBINED','IMPROVED && !root && mode==COMBINED && inner==1'),('root?10:(IMPROVED && mode==COMBINED?1:4)','root?10:(IMPROVED && mode==COMBINED?inner:4)')]:
            assert src.count(before)==1
            src=src.replace(before,after)
        cpp.write_text(src)
        code=p.read_text()
        assert code.count('int budget=4096;')==1
        p.write_text(code.replace('int budget=4096;','inner=16; int budget=4096;'))
        try:
            variants.ROOT=dst
            return Fast(Adapter())
        finally:variants.ROOT=base
