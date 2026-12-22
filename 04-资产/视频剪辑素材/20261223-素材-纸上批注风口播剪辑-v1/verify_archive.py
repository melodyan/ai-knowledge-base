"""Read-only archive verification. Python 3.10+."""
import csv,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(2**20),b''):h.update(block)
 return h.hexdigest()
with (root/'文件清单.csv').open(encoding='utf-8-sig',newline='') as doc:
 rows=list(csv.reader(doc))[1:]
bad=[]; total=0
for rel,sz,sha in rows:
 p=(root/rel).resolve()
 if not p.is_relative_to(root) or not p.is_file() or p.stat().st_size!=int(sz) or digest(p)!=sha:
  bad.append(rel)
 total+=int(sz)
print("Files checked:",len(rows),"bytes:",total,"mismatches:",len(bad),flush=True)
if bad:print('\n'.join(bad));sys.exit(1)
