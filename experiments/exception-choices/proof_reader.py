"""Create a portable MathML reading copy of the mathematical appendix."""
import subprocess as sp
from instances import HOME
s=sp.check_output(['pandoc','--from=gfm+tex_math_dollars','--to=html5','--no-highlight','--mathml',str(HOME/'THEORY.md')]).decode()
assert 'merror' not in s and '$$' not in s
p=HOME/'Proofs.html'
p.write_text("""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LockLab 18 • Proofs and qualifications</title>
<style>
*{box-sizing:border-box} body{margin:0 auto;border-top:6px solid #006b66;background:#f2f5f5;color:#183445;font:18px/1.61 Georgia,serif}
main{margin:0 auto;max-width:880px;background:#fff;padding:3.5rem clamp(1.15rem,5vw,4.6rem) 6rem}
nav,header,h1,h2,h3{font-family:system-ui,sans-serif;line-height:1.24}
header{letter-spacing:.12em;text-transform:uppercase;color:#006b66;font-size:.76rem;font-weight:bold}
nav{margin:1.4rem 0;font-size:.93rem;display:flex;flex-wrap:wrap;gap:.85em}
h1{font-size:clamp(1.8rem,4vw,2.45rem);letter-spacing:-.034em}
h2{font-size:1.48rem;margin-top:2.5rem;padding-top:1.7rem;border-top:2px solid #d2dfdf;color:#065f5c}
h3{font-size:1.16rem;margin-top:2rem;color:#75385c}
li{margin:.55rem 0}li p{margin:0}a{color:#006860;text-underline-offset:.18em}strong{font-weight:700}
math[display="block"]{display:block;padding:.9em .6em;overflow-x:auto;background:#f2f7f8;font-size:1.06em}
math{font-family:"Latin Modern Math","Cambria Math",math}
@media print{body{border:0;font-size:11pt}main{padding:.5cm}h1,h2,h3{break-after:avoid}math[display="block"]{break-inside:avoid}}
</style></head><body><main><header>BOOLEAN LOCK LAB &nbsp; / &nbsp; MATHEMATICAL APPENDIX FOR REVIEW</header>
<nav><a href="../../research-notes/LockLab-Exception-Choices.pdf">Read the study</a> <a href="THEORY.md">Markdown source</a> <a href="README.md">Reproduction guide</a></nav>
"""+s+"</main></body></html>\n")
