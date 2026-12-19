"""Score offline paired correctness records. No models, traffic or generation."""
from pathlib import Path
import pandas as pd
import numpy as np

KEY=['scenario','family','method','state']
CELL=KEY+['run_id']
META=['model_id','cohort_id','protocol_id']
FIELDS=CELL+META+['sample_id','clean_correct','evaluated_correct']

def reference(path):
    r=pd.read_csv(path,keep_default_na=False).iloc[:,:8].copy()
    if len(r)!=36 or r.duplicated(KEY).any() or r.groupby('table').size().to_dict()!={12:4,13:4,14:4,15:8,16:8,17:8}:
        raise ValueError('Invalid reference matrix')
    if not np.allclose(r.published_robust_pct+r.published_asr_pct,100,rtol=0,atol=1e-8):
        raise ValueError('Reference units or complements differ')
    return r

def comparisons(r):
    keys=['table','scenario','family','method']
    metrics=['published_clean_pct','published_robust_pct','published_asr_pct']
    z=r.pivot(index=keys,columns='state',values=metrics)
    delta=z.xs('Retrained',level=1,axis=1)-z.xs('Initial',level=1,axis=1)
    if len(delta)!=18 or delta.isna().any().any(): raise ValueError('Incomplete pairing')
    delta.columns=['clean_change_pp','robust_change_pp','asr_change_pp']
    return delta.round(6).reset_index()

def baseline(folder):
    rows=[]
    for case in ('UAV','AP','GCS'):
        a=pd.read_csv(folder/(case+'.csv'),index_col=0)
        if list(a.index)!=list(a.columns) or not a.index.is_unique:raise ValueError('Class mismatch')
        x=a.to_numpy()
        if x.dtype.kind not in 'iu' or (x<0).any() or not x.sum():raise ValueError('Invalid counts')
        rows.append([case,x.sum(),x.trace(),100*x.trace()/x.sum()])
    return pd.DataFrame(rows,columns=['scenario','clean_test_rows','clean_correct','clean_accuracy_pct'])

def score(r,records):
    if len(records)==0:raise ValueError('No observations')
    if set(records)!=set(FIELDS):raise ValueError('Expected paired correctness schema only')
    d=records[FIELDS].copy()
    if d.isna().any().any():raise ValueError('Missing fields')
    for name in FIELDS:
        d[name]=d[name].astype(str).str.strip()
        if d[name].eq('').any() or d[name].str.match(r'^[=+@-]').any():raise ValueError('Invalid field '+name)
    if d.duplicated(CELL+['sample_id']).any():raise ValueError('Duplicate observation')
    if not d.merge(r[KEY],on=KEY,how='left',indicator=True)._merge.eq('both').all():raise ValueError('Unknown condition')
    for name in ['clean_correct','evaluated_correct']:
        if not d[name].isin(['0','1']).all():raise ValueError('Expected binary outcomes')
        d[name]=d[name].astype(int)
    if (d.groupby(CELL)[META].nunique()>1).any().any():raise ValueError('Mixed model, cohort or protocol')
    rows=[]
    for group,g in d.groupby(CELL+META):
        correct=int(g.clean_correct.sum())
        if not correct:raise ValueError('Undefined conditional rate with no correct clean cases')
        lost=int(((g.clean_correct==1)&(g.evaluated_correct==0)).sum())
        rows.append([*group,len(g),correct,lost,100*correct/len(g),100*(correct-lost)/correct,100*lost/correct])
    result=pd.DataFrame(rows,columns=CELL+META+['paired_n','clean_correct_n','new_errors_n','local_clean_pct','local_robust_pct','local_asr_pct'])
    merged=r.merge(result,on=KEY,how='left',validate='one_to_many')
    for m in ['clean','robust','asr']:
        merged['delta_'+m+'_pp']=merged['local_'+m+'_pct']-merged['published_'+m+'_pct']
    merged['status']=np.where(merged.run_id.isna(),'unmeasured','paired counts supplied, provenance requires review')
    return merged

def evaluate(folder,out,paired=None):
    out.mkdir(exist_ok=True,parents=True)
    r=reference(folder/'reference.csv')
    baseline(folder).to_csv(out/'clean-only.csv',index=False)
    comparisons(r).to_csv(out/'published-changes.csv',index=False)
    all_fields=r.loc[r.method=='all',['scenario','family','state','published_clean_pct','published_robust_pct']]
    cases=r[r.method!='all'].merge(all_fields,on=['scenario','family','state'],suffixes=('_difs','_all'),validate='many_to_one')
    assert len(cases)==24
    for metric in ['clean','robust']:
        k='published_'+metric+'_pct'
        cases[metric+'_diff_pp']=(cases[k+'_difs']-cases[k+'_all']).round(6)
    cases.to_csv(out/'published-methods.csv',index=False)
    if paired is not None:
        result=score(r,pd.read_csv(paired,dtype=str,keep_default_na=False))
    else:
        result=r.assign(status='unmeasured')
        for m in ['clean','robust','asr']:
            result['local_'+m+'_pct']=np.nan
            result['delta_'+m+'_pp']=np.nan
    result.to_csv(out/'comparison.csv',index=False)
    pd.DataFrame(columns=FIELDS).to_csv(out/'paired-template.csv',index=False)
    return result
