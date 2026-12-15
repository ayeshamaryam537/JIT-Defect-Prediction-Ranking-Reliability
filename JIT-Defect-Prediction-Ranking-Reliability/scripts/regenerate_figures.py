"""Regenerate original Cell 19 / 25 plot designs using frozen CSV summaries only.
PNG rendering can differ across matplotlib/font versions; no frozen file is overwritten.
"""
import argparse, io, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--input-dir',required=True);p.add_argument('--output-dir',required=True);a=p.parse_args()
root=Path(a.input_dir); ANALYSIS_DIR=Path(a.output_dir); ANALYSIS_DIR.mkdir(parents=True,exist_ok=False); OUT=ANALYSIS_DIR
files={'B':'a3_rq_analysis_20261213_110143_397080.zip','C':'a3_final_sensitivity_20261213_114153_563574.zip'}
Z={k:zipfile.ZipFile(root/f) for k,f in files.items()}
def load(k,name):
 hits=[x for x in Z[k].namelist() if x.endswith('/'+name)];assert len(hits)==1
 return pd.read_csv(io.BytesIO(Z[k].read(hits[0])))
MODELS=['LR','Size_LR','GB','RF','ET']
project_primary=load('B','project_performance_primary.csv');PROJECTS=sorted(project_primary.Project.unique())
pair_df=load('B','paired_AP_differences.csv');size_cohort=load('B','test_size_cohort_summary.csv');removal_df=load('B','project_removal_metric_changes.csv');size_spread=load('B','test_size_metric_spread.csv')
common=load('B','test_size_design.csv').query('Requested_N==2000 and Actual_N==2000').Project.tolist()
perm_summary=load('C','GB_validation_permutation_summary.csv')
# Cell 19: Generate figures and final analysis exports
# Project AP improvement forest plot: RF minus GB is not chosen as a significance test.
fig,ax=plt.subplots(figsize=(8,6))
q=pair_df[(pair_df.Model_A=='GB')&(pair_df.Model_B=='RF')&pair_df.Scope.isin(PROJECTS)].set_index('Scope').loc[PROJECTS]
y=np.arange(len(q)); ax.hlines(y,q.CI_low,q.CI_high);ax.scatter(q.Estimate,y);ax.axvline(0,ls='--');ax.set_yticks(y,labels=[p.replace('apache/','') for p in PROJECTS]);ax.set_xlabel('AP difference: GB − RF (95% descriptive bootstrap interval)');ax.set_title('Paired project-level AP differences');fig.tight_layout();fig.savefig(ANALYSIS_DIR/'project_AP_difference_forest.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5));q=project_primary.pivot(index='Project',columns='Model',values='AP_rank').reindex(columns=MODELS);im=ax.imshow(q,cmap='viridis_r',vmin=1,vmax=5,aspect='auto');ax.set_xticks(range(len(MODELS)),MODELS);ax.set_yticks(range(len(q)),[x.replace('apache/','') for x in q.index]);fig.colorbar(im,ax=ax,label='AP rank');ax.set_title('Project-wise model ranks (seed 42)');fig.tight_layout();fig.savefig(ANALYSIS_DIR/'project_rank_heatmap.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5))
for scope,g in size_cohort.query('Metric=="AP"').groupby('Scope'):
    g=g.sort_values('Requested_N');ax.plot(g.Requested_N,g.Mean_best_set_match,marker='o',label=scope)
ax.set_ylim(-.03,1.03);ax.set_xlabel('Requested test commits per project');ax.set_ylabel('Mean probability of exact best-set match');ax.legend();fig.tight_layout();fig.savefig(ANALYSIS_DIR/'test_size_stability.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(10,5));q=removal_df.query('Metric=="AP" and Model in ["RF","GB"]').pivot(index='Scenario',columns='Model',values='Delta');q.plot.bar(ax=ax);ax.axhline(0);ax.set_ylabel('Change in pooled AP');fig.tight_layout();fig.savefig(ANALYSIS_DIR/'project_removal_AP.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5));q=size_spread[(size_spread.Metric=='AP') & size_spread.Project.isin(common)];q=q.groupby(['Requested_N','Model'],as_index=False).Interval_width.mean()
for model,g in q.groupby('Model'):
    ax.plot(g.Requested_N,g.Interval_width,marker='o',label=model)
ax.set_xlabel('Test commits per project');ax.set_ylabel('Mean empirical 95% AP spread width');ax.legend();fig.tight_layout();fig.savefig(ANALYSIS_DIR/'test_size_AP_spread.png',dpi=180);plt.close(fig)
# AP minus prevalence for descriptive between-project context.
fig,ax=plt.subplots(figsize=(9,5));q=project_primary.pivot(index='Project',columns='Model',values='AP_minus_prevalence');q.plot.bar(ax=ax);ax.set_ylabel('AP minus project prevalence');fig.tight_layout();fig.savefig(ANALYSIS_DIR/'project_AP_gain.png',dpi=180);plt.close(fig)

fig,ax=plt.subplots(figsize=(8,6));q=perm_summary.sort_values('mean');ax.barh(q.Feature,q['mean'],xerr=q['std']);ax.axvline(0,color='black',linewidth=.7);ax.set_xlabel('Validation AP decrease (mean ± SD across permutations)');fig.tight_layout();fig.savefig(OUT/'GB_validation_permutation_importance.png',dpi=180);plt.close(fig)
print("Generated",len(list(OUT.glob("*.png"))),"plots")
