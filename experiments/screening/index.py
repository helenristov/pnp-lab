"""Create an offline proof index with the actual partial key, on a copy of the output."""
from pathlib import Path
import subprocess,sys,json
from solve import read
from cube import covers
root=Path(__file__).resolve().parent
n,rows=read(root/'old/weave-32.nae')
s=(root/'results/free-960.txt').read_text().strip()
assert n==len(s)==3072 and s.count('*')==960 and covers(rows,s)
document=subprocess.check_output(['pandoc','THEORY.md','-s','-f','markdown+tex_math_dollars','-t','html5','--mathml','--toc','--toc-depth=2','--metadata','lang=en','--metadata','pagetitle=LockLab Note 22 | Proofs and live example','--include-in-header','proof-style.html','--include-before-body','demo.html'],cwd=root,text=True)
assert document.count('__TEMPLATE__')==document.count('__ROWS__')==1
doc=document.replace('__TEMPLATE__',s).replace('__ROWS__',json.dumps(rows,separators=(',',':')))
Path(sys.argv[1] if len(sys.argv)>1 else 'LockLab-Screening-Proofs.html').write_text(doc)
