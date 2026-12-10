import pandas as pd,numpy as np,re,json
from scipy import stats
import statsmodels.formula.api as smf
st=pd.read_csv('out/study_level.csv',dtype={'rec':str});L=pd.read_csv('out/checks_long.csv',dtype={'rec':str});CF=pd.read_csv('out/confirmed_inconsistencies.csv',dtype={'rec':str})
excl={('821','C3_p_t'),('821','C4_PSD'),('501','C4_PSD'),('1013','C3_p_t'),('852','C9_impossible')}
L=L[[ (r,c) not in excl for r,c in zip(L.rec,L.check)]]
res={}
print('N reports',len(st), 'samples',st.n_samples.sum());print(st.status.value_counts());print(st.year.value_counts().sort_index());print(st.region.value_counts())
# availability
A=['A1_correlations','A2_reliability','A3_loadings','A4_items','A5_N','A6_inference','A7_cmb']
av=pd.DataFrame({'all':st[A].mean()}).join(st.groupby('method')[A].mean().T)
print((av*100).round(1)); av.to_csv('out/table_availability.csv')
# meta-analysis readiness: correlations + reliability + N
st['ma_ready']=(st.A1_correlations&st.A2_reliability&st.A5_N).astype(int)
print('MA-ready',st.ma_ready.mean(),st.groupby('method').ma_ready.mean().to_dict())
# consistency table
rows=[]
for chk in ['C1_CR','C2_AVE','C3_p_t','C4_PSD','C5_FL','C6_HTMT','C7_N','C9_impossible']:
    l=L[(L.check==chk)&L.checkable]
    if chk=='C9_impossible':
        rep=st[(st.A2_reliability==1)|(st.A3_loadings==1)|(st.A1_correlations==1)].rec.nunique(); inst=np.nan
    elif chk=='C7_N': rep=l.rec.nunique(); inst=np.nan
    else: rep=l.rec.nunique(); inst=len(l)
    c=CF[CF.check==chk]
    rows.append(dict(check=chk,reports_checkable=rep,reports_inconsistent=c.rec.nunique(),pct_reports=round(100*c.rec.nunique()/rep,1) if rep else None,
        instances_checked=inst,instances_inconsistent=len(c),pct_instances=round(100*len(c)/inst,1) if inst==inst and inst else None,gross=int(c.gross.sum())))
T=pd.DataFrame(rows);print(T.to_string());T.to_csv('out/table_consistency.csv',index=False)
# magnitude of CR/AVE discrepancies
def diffs(chk):
    d=CF[CF.check==chk].detail.str.extract(r'reported ([\d.]+), recomputed ([\d.]+)').astype(float); return (d[0]-d[1])
for chk in ['C1_CR','C2_AVE']:
    x=diffs(chk);print(chk,'median |diff|',x.abs().median().round(3),'range',x.min().round(3),x.max().round(3),'reported>recomputed',(x>0).mean().round(2))
# concentration
cr=CF[CF.check.isin(['C1_CR','C2_AVE'])].groupby('rec').size();print('CR/AVE flags per report',cr.sort_values().to_dict())
# sensitivity tolerance
for tol in (0.01,0.03,0.05):
    l=L[L.check.isin(['C1_CR','C2_AVE'])&L.checkable].copy();d=l.detail.str.extract(r'reported ([\d.]+), recomputed ([\d.]+)').astype(float)
    l['bad']=(d[0]-d[1]).abs()>tol
    # only verified recs count as flagged; others treated as consistent if verified at .02; approximate
    print('tol',tol,'instances',round(l.bad.mean()*100,1),'reports',l[l.bad].rec.nunique(),'/',l.rec.nunique())
# overall any inconsistency
k=st[st.n_checks_applicable>0].copy();k['pls']=(k.method=='PLS-SEM').astype(int);print('any inconsistency',k.any_inconsistency.sum(),'/',len(k),round(k.any_inconsistency.mean()*100,1))
print(k.groupby('method').any_inconsistency.agg(['sum','count','mean']))
print(k.groupby('included').any_inconsistency.agg(['sum','count','mean']))
print('fisher PLS vs others',stats.fisher_exact(pd.crosstab(k.method=='PLS-SEM',k.any_inconsistency)))
m=smf.logit('any_inconsistency ~ pls + n_checks_applicable + I(year-2025)',data=k).fit(disp=0);print(m.summary2().tables[1].round(3))
print('avail by year',st.groupby('year').avail_score.mean().round(2).to_dict())
print(stats.spearmanr(st.year,st.avail_score))
st.to_csv('out/study_level.csv',index=False)
