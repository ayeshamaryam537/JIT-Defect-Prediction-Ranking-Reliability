"""Rebuild integrated EMSE Tables S2-S7 from the unchanged frozen CSVs.
No training, private manuscript access or joblib deserialization. Output is separate.
Based on the original integrated-table generation logic; author review required before release.
Usage: python build_emse_supplement.py --input-dir PATH_TO_FROZEN --output-dir NEW_DIRECTORY
"""
import argparse, csv, glob, zipfile
from pathlib import Path
import pandas as pd
p=argparse.ArgumentParser(); p.add_argument('--input-dir', required=True); p.add_argument('--output-dir', required=True); args=p.parse_args()
root=Path(args.input_dir); out=Path(args.output_dir);out.mkdir(parents=True,exist_ok=False)
Z={}
for key,stem in [('A','corrected_outputs'),('B','rq_analysis'),('C','final_sensitivity')]:
    paths=list(root.glob('a3_'+stem+'*.zip')); assert len(paths)==1,(stem,paths);Z[key]=zipfile.ZipFile(paths[0])
def rd(k,n):
    z=Z[k];return pd.read_csv(z.open(next(x for x in z.namelist() if x.endswith('/'+n+'.csv'))))
def val(x,n=4):return '—' if pd.isna(x) else f'{x:.{n}f}'
def rank(x):return '—' if pd.isna(x) else f'{x:g}'
count=1
def table(headers,rows,widths=None,size=9):
    global count
    count+=1
    with (out/f'Table_S{count}.tsv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,delimiter='\t',lineterminator='\n');writer.writerow(headers);writer.writerows(rows)
    print(f'S{count}: {len(rows)} data rows')
a=rd('B','project_performance_primary');table(['Project','Model','AP','R@20','MCC','Prec.','Recall','F1','Ranks AP/R@20/MCC'],[(r.Project.replace('apache/',''),r.Model,*[val(getattr(r,c)) for c in ['AP','Recall20','MCC','Precision','Recall','F1']],'/'.join(rank(getattr(r,c)) for c in ['AP_rank','Recall20_rank','MCC_rank'])) for r in a.itertuples()],[1.14,.65,.68,.68,.68,.68,.68,.68,1.13],8.5)
a=rd('B','project_removal_metric_changes');v=a.pivot(index=['Scenario','Model'],columns='Metric',values='Delta').reset_index();table(['Removed','Model','Δ AP','Δ R@20','Δ MCC','Δ Prec.','Δ Recall','Δ F1'],[(r.Scenario.replace('apache/','').replace('Remove_',''),r.Model,*[val(getattr(r,c)) for c in ['AP','Recall20','MCC','Precision','Recall','F1']]) for r in v.itertuples()],[1.55,.75,.78,.78,.78,.78,.78,.8],8.5)
a=rd('B','project_removal_ranking_changes');table(['Removed','Metric','Winner','Changed?','τ-b','LR','Size LR','GB','RF','ET'],[(r.Scenario.replace('apache/',''),r.Metric,r.New_best,'Yes' if r.Ranking_changed else 'No',val(r.Kendall_tau_b,2),*[rank(getattr(r,c)) for c in ['LR_rank','Size_LR_rank','GB_rank','RF_rank','ET_rank']]) for r in a.itertuples()],[1.5,.74,.78,.65,.57,.55,.64,.55,.51,.51],8.5)
a=rd('A','pooled_test_all_seeds');table(['Seed','Model','Threshold','AP','R@20','MCC','Ranks AP/R@20/MCC'],[(r.Seed,r.Model_ID,val(r.Threshold,2),val(r.PR_AUC_AP),val(r.Recall_at_Top20),val(r.MCC),'/'.join(rank(getattr(r,c)) for c in ['AP_rank','Recall20_rank','MCC_rank'])) for r in a.itertuples()],[.65,1.1,.95,.95,.95,.95,1.45],9)
a=rd('C','GB_validation_permutation_summary');table(['Predictor/group','Mean AP decrease','Sample SD'],[(r.Feature,val(r.mean,6),val(r.std,6)) for r in a.itertuples()],[2.6,2.2,2.2],9)
a=rd('C','LR_validation_ablation');table(['Scenario','C','Threshold','AP','R@20','MCC'],[(r.Scenario.replace('_',' '),r.C,val(r.Threshold,2),val(r.AP,6),val(r.Recall20,6),val(r.MCC,6)) for r in a.itertuples()],[2.65,.65,.85,.95,.95,.95],9)
for z in Z.values():z.close()
print("PASS: six supplemental tables generated from archived CSVs.")
