import glob,zipfile,pandas as pd,json,numpy as np,hashlib,io,os
from sklearn.metrics import average_precision_score,matthews_corrcoef,precision_score,recall_score,f1_score
from scipy.stats import kendalltau,rankdata
import argparse
from pathlib import Path
parser=argparse.ArgumentParser();parser.add_argument('--input-dir',default='.');args=parser.parse_args();root=Path(args.input_dir)
Z={k:zipfile.ZipFile(glob.glob(str(root/('a3_'+v+'*.zip')))[0]) for k,v in [('A','corrected_outputs'),('B','rq_analysis'),('C','final_sensitivity')]}
def get(k,f):return Z[k].read(next(n for n in Z[k].namelist() if n.endswith('/'+f)))
def df(k,f):return pd.read_csv(io.BytesIO(get(k,f)),compression='gzip' if f.endswith('.gz') else None)
def js(k,f):return json.loads(get(k,f))
M=['LR','Size_LR','GB','RF','ET']; metrics=['AP','Recall20','MCC','Precision','Recall','F1']; F=js('A','experiment_manifest.json')['model_features']['LR']
raw=pd.read_csv(root/'apachejit_total.csv');ret=raw[raw.project!='apache/hadoop'].copy();ret['utc_year']=pd.to_datetime(ret.author_date,unit='s',utc=True).dt.year;ret['split']=np.select([ret.utc_year<=2015,ret.utc_year==2016],['train','validation'],default='test');mem=df('A','split_membership.csv.gz');p=df('A','test_predictions.csv');alls=df('A','test_predictions_all_seeds.csv.gz');v=df('A','validation_predictions.csv');
print('columns',mem.columns.tolist(),p.columns.tolist());print('raw',raw.shape,raw.buggy.sum(),raw.isna().sum().sum(),raw.commit_id.duplicated().sum(),'ret',len(ret));print(ret.groupby('split').buggy.agg(['size','sum']));print('duplicates',ret.duplicated(F+['buggy'],keep=False).sum(),ret[ret.duplicated(F+['buggy'],keep=False)].groupby(F+['buggy']).ngroups)
print('md5',hashlib.md5(open(root/'apachejit_total.csv','rb').read()).hexdigest());print('models hashes',all(hashlib.sha256(get('A',m['File'])).hexdigest()==m['SHA256'] for m in js('A','freeze_manifest.json')['models']))
print('manifest link',hashlib.sha256(get('A','experiment_manifest.json')).hexdigest()==js('C','sensitivity_plan.json')['source_manifest_sha256'],hashlib.sha256(get('B','analysis_plan.json')).hexdigest()==js('C','sensitivity_plan.json')['rq_plan_sha256'])
print('metadata match',mem.merge(ret,on='commit_id',suffixes=('_a','_b')).pipe(lambda x:(len(x),(x.project_a==x.project_b).all(),(x.buggy_a==x.buggy_b).all(),(x.split_a.replace({'val':'validation'})==x.split_b).all())))
def score(t,m,prob=None,pred=None):
 y=t.TrueLabel.to_numpy();pr=t[m+'_prob'].to_numpy() if prob is None else prob;d=t[m+'_pred'].to_numpy() if pred is None else pred;k=int(np.ceil(.2*len(y))); order=np.lexsort((t.commit_id.to_numpy(),-pr));return np.array([average_precision_score(y,pr),y[order[:k]].sum()/y.sum(),matthews_corrcoef(y,d),precision_score(y,d,zero_division=0),recall_score(y,d),f1_score(y,d,zero_division=0)])
print('p cols',p.columns)
print('split map',mem.merge(ret,on='commit_id',suffixes=('_a','_b')).groupby(['split_a','split_b']).size())
base=df('A','pooled_test_all_seeds.csv'); cols=['PR_AUC_AP','Recall_at_Top20','MCC','Precision','Recall','F1'];errs=[]
for (seed,m),g in base.groupby(['Seed','Model_ID']):
 q=alls[alls.Seed==seed];errs.extend(abs(score(q,m)-g[cols].iloc[0].to_numpy(float)))
print('pooled all seeds metrics',len(errs),max(errs));print('seed42 same',p.equals(alls[alls.Seed==42].reset_index(drop=True)))
pp=df('B','project_performance_all_seeds.csv');errs=[]
for _,row in pp.iterrows():
 q=alls[(alls.Seed==row.Seed)&(alls.project==row.Project)];errs.extend(abs(score(q,row.Model)-row[metrics].to_numpy(float)))
print('project metrics',len(errs),max(errs))
err=[]
for _,row in df('B','project_removal_metric_changes.csv').iterrows():
 q=p[~p.project.isin(row.Removed.split(' + '))] if ' + ' in row.Removed else p[p.project!=row.Removed];
 # use scenario labels to resolve joint
 if 'Camel' in row.Scenario and 'Flink' in row.Scenario or row.Removed_N==11837:q=p[~p.project.isin(['apache/camel','apache/flink'])]
 if len(q)!=row.Remaining_N: print('removal issue',row.Scenario,row.Removed,len(q),row.Remaining_N);break
 err.append(abs(score(q,row.Model)[metrics.index(row.Metric)]-row.After_removal))
print('removals',len(err),max(err) if err else None)
ref=df('C','duplicate_refit_predictions.csv');print('refit cols',ref.columns.tolist());rr=df('C','duplicate_refit_test_results.csv');print(rr.columns.tolist());print(rr.to_string(index=False));print(df('C','GB_error_examples_for_review.csv').head().to_string(index=False))
# verify validation primary probabilities and thresholds; all seed thresholds from saved validation search
valsum=df('A','validation_selected_models.csv');ev=[]
for _,r in valsum.iterrows():
 m=r.Model_ID; pr=v[m+'_prob'].to_numpy();ev.extend(abs(score(v,m,pr,(pr>=r.Threshold).astype(int))-r[cols].to_numpy(float)))
print('validation primary metrics',len(ev),max(ev))
thresholds=df('A','validation_threshold_search.csv');print('threshold columns',thresholds.columns.tolist())
print('bootstrap shapes',[(k,a.shape) for k,a in np.load(io.BytesIO(get('B','bootstrap_arrays.npz'))).items()]);print('bootstrap metric table',df('B','bootstrap_metric_intervals.csv').head().to_string(index=False))
print('time rows',df('B','temporal_window_repetitions.csv').shape,df('B','temporal_window_summary.csv').shape)
print('cohort summary counts',df('B','test_size_design.csv').Effective_repeats.value_counts().to_dict())
print('eligibility',df('C','eligibility_project_membership.csv').head().to_string(index=False))
err=[]
for _,r in rr.iterrows():err.extend(abs(score(ref.rename(columns={'buggy':'TrueLabel'}),r.Model)-r[metrics].to_numpy(float)))
print('refit metrics',len(err),max(err));
perm=df('C','GB_validation_permutation_repetitions.csv');sumperm=df('C','GB_validation_permutation_summary.csv').set_index('Feature');calc=perm.groupby('Feature').AP_drop.agg(['mean','std']);print('perm rows',len(perm),'max diff',abs(calc-sumperm).max().max())
print('error review missing',[(m,df('C',m+'_error_examples_for_review.csv').Student_review.isna().sum()) for m in ['GB','RF']]);print('GB/RF confusion',[(m,int(((p.TrueLabel==1)&(p[m+'_pred']==1)).sum()),int(((p.TrueLabel==0)&(p[m+'_pred']==1)).sum()),int(((p.TrueLabel==0)&(p[m+'_pred']==0)).sum()),int(((p.TrueLabel==1)&(p[m+'_pred']==0)).sum())) for m in ['GB','RF']])
print('year check',df('B','year_and_strict_eligibility_sensitivity.csv').head())
# Detailed cross-checks of saved summaries and interval arrays, not regeneration of random draws.
thresholds=thresholds.assign(dist=(thresholds.Threshold-.5).abs()); winners=thresholds.sort_values(['Validation_MCC','dist','Threshold'],ascending=[False,True,True]).drop_duplicates(['Model_ID','Seed']); vr=df('A','validation_results_all_seeds.csv');print('threshold winners',np.allclose(winners.merge(vr,on=['Model_ID','Seed']).Threshold_x,winners.merge(vr,on=['Model_ID','Seed']).Threshold_y))
arr=np.load(io.BytesIO(get('B','bootstrap_arrays.npz')));projects=sorted(p.project.unique()); e=[]
for r in df('B','bootstrap_metric_intervals.csv').itertuples():
 j=M.index(r.Model); k=metrics.index(r.Metric)
 if r.Scope in projects:x=arr['project'][:,projects.index(r.Scope),j,k]
 else:x=arr[{'Pooled_fixed_projects':'pool','Macro_project_resampled':'macro','Macro_fixed_projects':'macro_fixed'}[r.Scope]][:,j,k]
 x=x[np.isfinite(x)];e.extend(abs(np.quantile(x,[.025,.975])-np.array([r.CI_low,r.CI_high])))
print('bootstrap interval endpoints',len(e),max(e));a=[]
for r in df('B','ranking_agreement_intervals.csv').itertuples():
 k=['AP','Recall20','MCC'].index(r.Metric);j=['Kendall_tau_b','Best_set_match','Best_set_overlap'].index(r.Agreement)
 x=arr['agreement'][:,projects.index(r.Scope),k,j] if r.Scope in projects else arr[{'Project_resampled_mean':'agreement_mean','Fixed_project_mean':'agreement_fixed'}[r.Scope]][:,k,j];x=x[np.isfinite(x)];a.extend(abs(np.quantile(x,[.025,.975])-np.array([r.CI_low,r.CI_high])))
print('agreement interval endpoints',len(a),max(a))
e=[]
for r in df('B','paired_AP_differences.csv').itertuples():
 j=M.index(r.Model_A);l=M.index(r.Model_B);x=arr['project'][:,projects.index(r.Scope),:,0] if r.Scope in projects else arr[{'Pooled_fixed_projects':'pool','Macro_project_resampled':'macro'}[r.Scope]][:,:,0];x=x[:,j]-x[:,l];x=x[np.isfinite(x)];e.extend(abs(np.quantile(x,[.025,.975])-np.array([r.CI_low,r.CI_high])))
print('paired AP endpoints',len(e),max(e))
size=df('B','test_size_repetitions.csv');design=df('B','test_size_design.csv');common=design.query('Requested_N==2000 and Actual_N==2000').Project.tolist();ss=size.groupby(['Project','Requested_N','Metric'],as_index=False).agg(match=('Best_set_match','mean'),overlap=('Best_set_overlap','mean'),tau=('Kendall_tau_b','mean'),N=('Actual_N','first'));e=[]
for r in df('B','test_size_cohort_summary.csv').itertuples():
 q=ss[(ss.Requested_N==r.Requested_N)&(ss.Metric==r.Metric)];q=q[q.N==r.Requested_N] if r.Scope=='Exact_size_only' else q[q.Project.isin(common)] if r.Scope=='Common_2000_cohort' else q;e.extend(abs(q[['match','overlap','tau']].mean().to_numpy()-[r.Mean_best_set_match,r.Mean_best_set_overlap,r.Mean_tau]))
print('cohort summary',len(e),max(e));sp=df('B','test_size_metric_spread.csv');e=[]
for r in sp.itertuples():
 q=size[(size.Project==r.Project)&(size.Requested_N==r.Requested_N)&(size.Metric==r.Metric)][r.Model].dropna();a,b=q.quantile([.025,.975]);e.append(abs((b-a)-r.Interval_width))
print('subsample spread',len(e),np.nanmax(e)); t=df('B','temporal_window_repetitions.csv');t1=t.pivot(index=['Project','Requested_N','Rep','Metric'],columns='Method',values='Prevalence');print('matched prevalence',np.allclose(t1.iloc[:,0],t1.iloc[:,1]),'undefined AP',t.query('Metric=="AP"').Best_set_match.isna().sum())
for m in ['GB','RF']:
 q=df('C',m+'_error_examples_for_review.csv').merge(p,on='commit_id',suffixes=('_e','_p'));print('examples',m,len(q),np.allclose(q[m+'_prob_e'],q[m+'_prob_p']),q.Error_type.value_counts().to_dict())
print('year metrics independently checked',max(abs(score(p[p.commit_year==int(r.Scenario[-4:])] if r.Scenario.startswith('Test_year') else p[p.commit_year!=2019] if r.Scenario=='Exclude_2019' else p[p.project!='apache/hadoop-hdfs'],r.Model)-np.array([r.AP,r.Recall20,r.MCC,r.Precision,r.Recall,r.F1])).max() for r in df('B','year_and_strict_eligibility_sensitivity.csv').itertuples()))
