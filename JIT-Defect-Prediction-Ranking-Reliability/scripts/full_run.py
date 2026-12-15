"""Explicit opt-in full reproduction. Uses original Cells 5–26 in a new folder.
Only hardcoded archive paths are replaced, plus a local dataset copy; no algorithm changes.
Not executed during packaging. Requires the recorded training environment.
"""
import argparse, json, shutil, os, hashlib, sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--work-dir',required=True);p.add_argument('--run',action='store_true');a=p.parse_args()
if not a.run: p.error('Full fitting and resampling are opt-in; add --run only when ready.')
root=Path(__file__).resolve().parents[1]; dest=Path(a.work_dir).resolve();dest.mkdir(parents=True,exist_ok=False)
import sklearn, numpy, pandas, scipy, joblib
expected={'scikit_learn':'1.6.1','numpy':'2.4.6','pandas':'2.2.3','scipy':'1.16.3','joblib':'1.6.0'}
actual={'scikit_learn':sklearn.__version__,'numpy':numpy.__version__,'pandas':pandas.__version__,'scipy':scipy.__version__,'joblib':joblib.__version__}
if actual!=expected or sys.version_info[:3]!=(3,13,18): raise RuntimeError(f'Original environment required: {expected}, Python 3.13.18; actual: {actual}, {sys.version}')
import matplotlib;matplotlib.use('Agg')
from IPython.display import display
shutil.copy2(root/'frozen/apachejit_total.csv',dest/'apachejit_total.csv');os.chdir(dest)
n=json.loads((root/'notebooks/airesearchexp (4).ipynb').read_text()); ns={'__name__':'__main__','display':display}
for i,c in enumerate(n['cells'],1):
 if i<5:continue
 code=''.join(c['source'])
 if i==12:
  code=code.replace("source = Path('a3_corrected_outputs_20261213_101622_172964')", "source = Path(OUT_DIR)").replace("archive = Path('a3_corrected_outputs_20261213_101622_172964.zip')", "archive = Path(str(OUT_DIR)+'.zip')")
 if i==20:
  code=code.replace("TRAIN_ZIP = Path('a3_corrected_outputs_20261213_101622_172964.zip')", "TRAIN_ZIP = Path(str(OUT_DIR)+'.zip')").replace("RQ_ZIP = Path('a3_rq_analysis_20261213_110143_397080.zip')", "RQ_ZIP = Path(str(ANALYSIS_DIR)+'.zip')")
 print(f'Executing cell {i}',flush=True);exec(compile(code,f'notebook_cell_{i}','exec'),ns)
print('New output archives in',dest,'; compare metrics with frozen results before drawing conclusions.')
