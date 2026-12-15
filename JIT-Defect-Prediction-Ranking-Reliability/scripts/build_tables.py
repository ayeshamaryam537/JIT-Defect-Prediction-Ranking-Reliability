import glob,zipfile,pandas as pd,json,numpy as np,io,os,re
from pathlib import Path
import argparse
parser=argparse.ArgumentParser(); parser.add_argument('--input-dir',default='.'); parser.add_argument('--output-dir',default='master_tables'); args=parser.parse_args(); root=Path(args.input_dir); D=Path(args.output_dir); D.mkdir(parents=True,exist_ok=True);(D/'figures').mkdir(exist_ok=True)
Z={k:zipfile.ZipFile(glob.glob(str(root/('a3_'+v+'*.zip')))[0]) for k,v in [('A','corrected_outputs'),('B','rq_analysis'),('C','final_sensitivity')]}
def get(k,f):return Z[k].read(next(n for n in Z[k].namelist() if n.endswith('/'+f)))
def df(k,f):return pd.read_csv(io.BytesIO(get(k,f)),compression='gzip' if f.endswith('.gz') else None)
M=['LR','Size_LR','GB','RF','ET']; N={'Size_LR':'Size-LR',**{m:m for m in M if m!='Size_LR'}}
def fmt(v,d=4):return '—' if pd.isna(v) else f'{v:.{d}f}'
def md(headers,rows):return '\n'+' | '.join(headers)+'\n'+' | '.join(['---']*len(headers))+'\n'+'\n'.join(' | '.join(map(str,row)) for row in rows)+'\n'
T={}; I=[]
def table(id,title,h,rows,source):T[id]=f'\n**Table {id}. {title}**\n'+md(h,rows);I.append((f'Table {id}',title,source))
raw=pd.read_csv(root/'apachejit_total.csv');mem=df('A','split_membership.csv.gz');
rows=[['Original file','2003–2019',f'{len(raw):,}',f'{raw.buggy.sum():,}',raw.project.nunique()],['Retained','2003–2019',f'{len(mem):,}',f'{mem.buggy.sum():,}',mem.project.nunique()]]
for k,lab,yr in [('train','Train','≤2015'),('val','Validation','2016'),('test','Complete test','2017–2019')]:
 q=mem[mem.split==k];rows.append([lab,yr,f'{len(q):,}',f'{q.buggy.sum():,}',q.project.nunique()])
q=mem[mem.Primary_test];rows.append(['Primary test','2017–2019',f'{len(q):,}',f'{q.buggy.sum():,}',q.project.nunique()]);table(1,'Dataset composition and chronological partitions',['Population','Period','Commits','Buggy','Projects/labels'],rows,'Raw CSV; A/split_membership.csv.gz; A/corrected_split_summary.csv')
table(2,'Predictors and selected feature sets',['Category','Features','Interpretation'],[['Size','la, ld','Lines added and deleted'],['Diffusion','nf, nd, ns, ent','Modified files, directories, subsystems; change entropy'],['History','ndev, age, nuc','Previous developers, elapsed time, unique changes'],['Experience','aexp, arexp, asexp','Author, recent and subsystem experience']],'A/experiment_manifest.json; notebook Cells 7–8')
v=df('A','validation_selected_models.csv').set_index('Model_ID');settings={'LR':('C ∈ {0.01, 0.1, 1, 10, 100}','C=0.1'),'Size_LR':('Same C grid','C=0.01'),'GB':('Trees 100/200; rate 0.05/0.10; depth 3/5','100; 0.10; 5'),'RF':('100 trees; depth 8/16; leaf 2/5','100; 16; 5'),'ET':('100 trees; depth 8/16; leaf 2/5','100; 16; 2')};table(3,'Validation search and selected seed-42 settings',['Model','Grid','Selected','Threshold'],[[N[m],*settings[m],fmt(v.loc[m,'Threshold'],2)] for m in M],'A/validation_all_candidates.csv; A/validation_selected_configurations.csv; A/freeze_manifest.json')
bv=df('B','validation_reference_baselines.csv');rv=bv[bv.Model=='Random'].mean(numeric_only=True);bvmaj=bv[bv.Model=='Majority'].iloc[0];c=['PR_AUC_AP','Recall_at_Top20','MCC','Precision','Recall','F1'];short=['AP','Recall20','MCC','Precision','Recall','F1'];rows=[[N[m],fmt(v.loc[m,'Threshold'],2),*[fmt(v.loc[m,x]) for x in c]] for m in M]+[['Majority','—',*[fmt(bvmaj[x]) for x in short]],['Random (mean)','0.50',*[fmt(rv[x]) for x in short]]];table(4,'Validation performance, with reference predictors',['Model','Threshold','AP','R@20','MCC','Precision','Recall','F1'],rows,'A/validation_selected_models.csv; B/validation_reference_baselines.csv')
p=df('A','pooled_test_primary_seed.csv').set_index('Model_ID');ci=df('B','bootstrap_metric_intervals.csv');ci=ci[(ci.Scope=='Pooled_fixed_projects')&(ci.Metric=='AP')].set_index('Model');b=df('A','reference_baseline_results.csv');r=b[b.Model=='Random reference'].mean(numeric_only=True);maj=b[b.Model=='Majority-class reference'].iloc[0];rows=[[N[m],fmt(p.loc[m,'PR_AUC_AP']),f'[{fmt(ci.loc[m,"CI_low"])}, {fmt(ci.loc[m,"CI_high"])}]',*[fmt(p.loc[m,x]) for x in c[1:]]] for m in M]+[['Majority',fmt(maj.PR_AUC_AP),'—','—','—','0.0000','0.0000','0.0000'],['Random (mean)',fmt(r.PR_AUC_AP),'—',*[fmt(r[x]) for x in c[1:]]]];table(5,'Pooled test performance and descriptive AP intervals',['Model','AP','95% AP interval','R@20','MCC','Precision','Recall','F1'],rows,'A/pooled_test_primary_seed.csv; A/reference_baseline_results.csv; B/bootstrap_metric_intervals.csv')
s=df('A','training_seed_summary.csv').set_index('Model_ID');table(6,'Pooled performance over five training seeds',['Model','AP mean ± SD','R@20 mean ± SD','MCC mean ± SD'],[[N[m],*[f'{fmt(s.loc[m,k+"_mean"],6)} ± {fmt(s.loc[m,k+"_std"],6)}' for k in c[:3]]] for m in M],'A/training_seed_summary.csv; A/pooled_test_all_seeds.csv')
pj=df('B','project_performance_primary.csv'); ag=df('B','rank_agreement_by_project.csv'); rows=[]
for pro,g in pj.groupby('Project'):
 g=g.set_index('Model');n=g.N.iloc[0];prev=g.Prevalence.iloc[0];a=ag[(ag.Project==pro)&(ag.Metric=='AP')].iloc[0];rows.append([pro.split('/')[-1],f'{n:,}',f'{prev*100:.2f}%',*[fmt(g.loc[m,'AP']) for m in M],fmt(a.Kendall_tau_b,1)])
macro=df('B','pooled_vs_macro.csv');rows.append(['Macro','—','—',*[fmt(macro[(macro.Model==m)&(macro.Metric=='AP')].Macro.iloc[0]) for m in M],'—']);table(7,'Project AP, prevalence, and agreement with pooled AP ranking',['Project','N','Bug rate',*[N[m] for m in M],'tau-b'],rows,'B/project_performance_primary.csv; B/pooled_vs_macro.csv; B/rank_agreement_by_project.csv')
a=df('B','ranking_agreement_intervals.csv');a=a[a.Scope=='Project_resampled_mean'];rows=[]
for met in ['AP','Recall20','MCC']:
 g=a[a.Metric==met].set_index('Agreement');t=g.loc['Kendall_tau_b'];b=g.loc['Best_set_match'];rows.append([met,fmt(t.Estimate),f'[{fmt(t.CI_low)}, {fmt(t.CI_high)}]',f'{b.Estimate*100:.2f}%',f'[{b.CI_low*100:.2f}%, {b.CI_high*100:.2f}%]'])
table(8,'Pooled–project ranking agreement (project-resampled intervals)',['Metric','Mean tau-b','95% interval','Best-set match','95% interval'],rows,'B/ranking_agreement_intervals.csv')
a=df('B','test_size_cohort_summary.csv');w=df('B','test_size_metric_spread.csv');common=df('B','test_size_design.csv').query('Requested_N==2000 and Actual_N==2000').Project.tolist();rows=[]
for n in [100,200,500,1000,2000]:
 def q(scope,met):return a[(a.Scope==scope)&(a.Metric==met)&(a.Requested_N==n)].iloc[0]
 com=q('Common_2000_cohort','AP');wid=w[(w.Project.isin(common))&(w.Requested_N==n)&(w.Metric=='AP')].Interval_width.mean();rows.append([f'{n:,}',f'{q("Capped_all_projects","AP").Mean_best_set_match*100:.2f}%',f'{q("Exact_size_only","AP").Mean_best_set_match*100:.2f}%',q('Exact_size_only','AP').Projects,f'{com.Mean_best_set_match*100:.1f}%',f'{q("Common_2000_cohort","Recall20").Mean_best_set_match*100:.1f}%',f'{q("Common_2000_cohort","MCC").Mean_best_set_match*100:.1f}%',fmt(com.Mean_tau),fmt(wid)])
table(9,'Test-size stability across cohorts and common-cohort AP spread',['N','Capped AP','Exact AP','Projects','Common AP','Common R@20','Common MCC','AP tau','AP width'],rows,'B/test_size_cohort_summary.csv; B/test_size_metric_spread.csv; B/test_size_design.csv')
e=df('C','eligibility_sensitivity.csv');dup=df('C','duplicate_sensitivity_comparison.csv');print(dup.Scenario.unique());y=df('B','year_and_strict_eligibility_sensitivity.csv');rem=df('B','project_removal_metric_changes.csv');rows=[]
for label,k,sc in [('Relaxed eligibility',e,'Eligibility_200_20'),('Primary',e,'Eligibility_300_30'),('Strict / no HDFS',e,'Eligibility_500_50'),('Test-only repeated rows removed',dup,'Fixed_models_remove_duplicate_test_rows'),('Repeated rows removed + refit',dup,'Deduplicated_refit'),('2017',y,'Test_year_2017'),('2018',y,'Test_year_2018'),('2019',y,'Test_year_2019'),('Exclude 2019',y,'Exclude_2019')]:
 g=k[k.Scenario==sc].set_index('Model');rows.append([label,f'{g.N.iloc[0]:,}',*[fmt(g.loc[m,'AP']) for m in M]])
table(10,'Principal AP sensitivity results',['Condition','N',*[N[m] for m in M]],rows,'C/eligibility_sensitivity.csv; C/duplicate_sensitivity_comparison.csv; B/year_and_strict_eligibility_sensitivity.csv')
# Error table supplementary, required 20 examples, exact rows not guessed.
er=df('C','GB_error_examples_for_review.csv');table('S1','Twenty selected GB examples at threshold 0.61 (descriptive observations)',['Commit','Project','Type','True','Score','Size','Files','Recorded observation'],[[r.commit_id[:8],r.project.split('/')[-1],r.Error_type,r.TrueLabel,fmt(r.GB_prob),r.Size,r.nf,r.Descriptive_comment] for r in er.itertuples()],'C/GB_error_examples_for_review.csv')
abl=df('C','LR_validation_ablation.csv');print(abl.columns.tolist());print(abl.to_string(index=False))
# preserve original generated figure bytes.
figs=[('1','project_AP_difference_forest.png','B','Paired project-level AP differences (GB minus RF) with descriptive 95% bootstrap intervals.'),('2','project_rank_heatmap.png','B','Project-wise AP ranks. Rank 1 represents the highest unrounded AP.'),('3','test_size_stability.png','B','AP best-set retention by requested test size and aggregation cohort.'),('4','test_size_AP_spread.png','B','Mean empirical AP spread across the common five-project cohort, by model.'),('5','project_removal_AP.png','B','Changes in pooled AP for GB and RF under test-only project removal.'),('6','GB_validation_permutation_importance.png','C','Frozen GB validation AP decrease, mean ± SD across 30 permutations per feature or joint feature group.')]
G={}
for id,f,k,caption in figs:
 (D/'figures'/f).write_bytes(get(k,f));G[id]=f'\n![Figure {id}. {caption}](figures/{f}){{width=95%}}\n';I.append((f'Figure {id}',caption,k+'/'+f))
(D/'figures'/'project_AP_gain.png').write_bytes(get('B','project_AP_gain.png'))
import pickle
(D/'Generated_Tables.md').write_text('\n\n'.join(T.values())); (D/'Table_Figure_Inventory.tsv').write_text('Item\tTitle\tSource\n'+'\n'.join('\t'.join(x) for x in I))
print('tables',list(T),'figs',list(G))
