from pathlib import Path
import json,csv,gzip
ROOT=Path(__file__).resolve().parent

def writecsv(path,rows):
    with path.open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def pack(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(obj,sort_keys=True,separators=(',',':')).encode(),mtime=0))

def unpack(path):
    return json.loads(gzip.decompress(path.read_bytes()))

