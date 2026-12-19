from pathlib import Path
s=Path('analyze.py').read_text().replace("manifest={r['id']:r for r in csv.DictReader(open('manifest.csv'))}","""import gzip
manifest={k:dict(family=g,label=l) for g,k,n,f,l in json.load(gzip.open('inputs.gz'))}""").replace('208*4','36*4')
s=s[:s.index('raw=[')]+"""groups={'Replay':['Random250'],'Confirm':['Confirm'],'SAT':['Confirm'],'UNSAT':['Confirm']}
"""+s[s.index("with open('summary.csv'"):]
import os
os.chdir('followup')
exec(s)
