"""No-training reproduction route. Verifies frozen inputs and rebuilds manuscript evidence.
Run from any directory; writes only to a new output directory.
"""
import argparse, hashlib, json, re, subprocess, sys, zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output-dir',required=True);a=p.parse_args()
root=Path(__file__).resolve().parents[1];out=Path(a.output_dir).resolve();out.mkdir(parents=True,exist_ok=False)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
for name,want in json.loads((root/'manifests/frozen_sha256.json').read_text()).items():
 f=root/'frozen'/name;assert sha(f)==want, name
 if f.suffix=='.zip':
  with zipfile.ZipFile(f) as z:assert z.testzip() is None, name
print('Frozen files and ZIP CRC checks passed',flush=True)
def run(name,args,log):
 with (out/log).open('w') as f:subprocess.run([sys.executable,str(root/'scripts'/name),'--input-dir',str(root/'frozen'),*args],check=True,stdout=f,stderr=subprocess.STDOUT)
run('build_tables.py',['--output-dir',str(out/'tables')],'tables.log')
run('regenerate_figures.py',['--output-dir',str(out/'plots')],'plots.log')
run('audit_saved_results.py',[],'audit.log')
s=(out/'audit.log').read_text(); tol=1e-12
for label,n in [('pooled all seeds metrics',150),('project metrics',1650),('removals',360),('validation primary metrics',30),('refit metrics',30),('bootstrap interval endpoints',840),('agreement interval endpoints',234),('paired AP endpoints',260),('cohort summary',135),('subsample spread',825)]:
 m=re.search(r'^'+re.escape(label)+r' (\d+) ([\deE.+-]+)$',s,re.M);assert m and int(m[1])==n and float(m[2])<tol,label
for t in ['models hashes True','manifest link True True','seed42 same True','threshold winners True','matched prevalence True']:
 assert t in s,t
assert re.search(r'^perm rows 390 max diff ([\deE.+-]+)$',s,re.M) and float(re.search(r'^perm rows 390 max diff ([\deE.+-]+)$',s,re.M)[1])<tol
assert (out/'tables/Generated_Tables.md').read_bytes()==(root/'generated_reference/Generated_Tables.md').read_bytes(),'table reproduction differs'
original=root/'generated_reference/original_figures';regenerated=out/'plots';copied=out/'tables/figures'
for f in original.glob('*.png'):
 assert (copied/f.name).read_bytes()==f.read_bytes(),f.name
 assert (regenerated/f.name).is_file(),f.name
print('PASS: numerical checks, identical generated tables, identical archived figure copies, seven plots regenerated.')
print('Regenerated plot pixels may differ by plotting environment; no historical model loading or fitting was performed.')
