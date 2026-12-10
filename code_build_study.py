import json,glob,os,re,pandas as pd,numpy as np
L=pd.read_csv('out/checks_long.csv',dtype={'rec':str}); C=pd.read_csv('out/confirmed_inconsistencies.csv',dtype={'rec':str})
w=pd.read_csv('worklist.csv',dtype=str).set_index('rec')
ch=pd.read_csv('../analysis/chars_final.csv',dtype={'Rec':str}).set_index('Rec')
excl={('821','C3_p_t'),('821','C4_PSD'),('501','C4_PSD'),('1013','C3_p_t'),('852','C9_impossible')}
rows=[]
for f in glob.glob('raw/rec*.json'):
    d=json.load(open(f)); rec=str(d['rec']); S=d['samples']
    meth=' '.join(str(s.get('method') or '') for s in S).lower(); sw=' '.join(str(s.get('software') or '') for s in S).lower()
    m='PLS-SEM' if 'pls' in meth or 'smartpls' in sw else ('CB-SEM' if re.search(r'cb-sem|cfa|amos|lavaan|mplus|lisrel|sem',meth+sw) else 'Regression/other')
    l=L[(L.rec==rec)&L.checkable]
    A=l[l.check.str.startswith('A')].groupby('check').inconsistent.max()
    cc=l[l.check.str.startswith('C')&(l.check!='C7_N')]
    cc=cc[cc.check.map(lambda c:(rec,c) not in excl)] if len(cc) else cc
    checks=set(cc.check)
    if rec in set(L[(L.check=='C7_N')&L.checkable].rec): checks.add('C7_N')
    c=C[C.rec==rec]
    rows.append(dict(rec=rec,year=int(w.loc[rec,'Year']) if str(w.loc[rec,'Year']).isdigit() else None,journal=w.loc[rec,'Journal'],
        status=w.loc[rec,'status'],included=w.loc[rec,'status']=='extracted',method=m,
        region=ch.loc[rec,'Region'] if rec in ch.index else 'not coded',
        n_samples=len(S),**{a:int(not v) for a,v in A.items()},avail_score=int((~A.astype(bool)).sum()),
        n_checks_applicable=len(checks),checks_applicable=';'.join(sorted(checks)),
        n_confirmed=len(c),checks_failed=';'.join(sorted(set(c.check))),any_inconsistency=int(len(c)>0)))
st=pd.DataFrame(rows).sort_values('rec',key=lambda s:s.astype(int))
st.to_csv('out/study_level.csv',index=False)
print(st.method.value_counts());print(st.groupby('method')[['avail_score','any_inconsistency']].mean())
print('reports with >=1 consistency check',(st.n_checks_applicable>0).sum(),'with confirmed',st.any_inconsistency.sum())
