"""Retrieve the exact ApacheJIT v1 CSV or copy an existing original file. Verify bytes."""
import argparse, hashlib, shutil, urllib.request
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,help='Existing original apachejit_total.csv');a=p.parse_args()
root=Path(__file__).resolve().parents[1];d=root/'frozen';d.mkdir(exist_ok=True);f=d/'apachejit_total.csv'
want='5097cbbbab8c4611a709b3cf95ac5c9fe5f62e619bab081911a2a247ddbed4e0'
def sha(path):
    with path.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
if f.exists():
    if sha(f)!=want:raise ValueError('Existing CSV checksum differs; preserve it elsewhere and obtain the exact original v1 file.')
else:
    tmp=d/'apachejit_total.csv.download'
    try:
        if a.source:shutil.copyfile(a.source,tmp)
        else:
            with urllib.request.urlopen('https://zenodo.org/records/5907002/files/apachejit_total.csv?download=1',timeout=120) as r,tmp.open('wb') as w:shutil.copyfileobj(r,w)
        if sha(tmp)!=want:raise ValueError('Downloaded CSV checksum differs from the original.')
        tmp.rename(f)
    finally:
        if tmp.exists():tmp.unlink()
print('Verified ApacheJIT v1 SHA-256:',sha(f))
