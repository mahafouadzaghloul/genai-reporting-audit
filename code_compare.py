import pandas as pd, re, difflib
a=pd.read_csv('out/checks_long.csv',dtype={'rec':str}); b=pd.read_csv('out_v/checks_long.csv',dtype={'rec':str})
vrecs=set(b.rec)
def key(r):
    d=str(r.detail)
    if r.check in('C1_CR','C2_AVE','C3_p_t'): d=d.split(':')[0]
    elif r.check=='C9_impossible': d=re.sub(r'[\d.=-]+$','',d)
    else: d=''
    d=re.sub(r'^h\d+[a-z]?\s*','',d.lower().strip());d=re.sub(r'[^a-z0-9]','',d)
    return d
for x in (a,b): x['key']=x.apply(key,axis=1); x['sample_i']=x.groupby('rec')['sample'].transform(lambda s: pd.factorize(s)[0])
def match(row,pool):
    c=pool[(pool.rec==row.rec)&(pool.check==row.check)&(pool.sample_i==row.sample_i)&pool.checkable]
    if c.empty: return None
    if row.key=='' : return c
    best=difflib.get_close_matches(row.key,c.key.tolist(),n=1,cutoff=0.75)
    if best: return c[c.key==best[0]]
    sig=lambda d: tuple(re.findall(r'(?:reported|t=|p=)\s*([<>=*.\d-]+)',str(d)))
    sg=sig(row.detail)
    if sg:
        m=c[c.detail.apply(sig)==sg]
        if not m.empty: return m
    return None
out=[]
for _,r in a[(a.inconsistent==True)&a.check.str.match('C[1-69]')].iterrows():
    if r.rec not in vrecs: st='not verified'
    else:
        m=match(r,b)
        if m is None or m.empty: st='unverifiable'
        elif m.inconsistent.any(): st='confirmed'
        else: st='not confirmed'
    out.append({**r.to_dict(),'verify':st})
o=pd.DataFrame(out);o.to_csv('out/flags_verified.csv',index=False)
print(o.groupby(['check','verify']).size().unstack(fill_value=0))
# LLM-2-only flags
new=[]
for _,r in b[(b.inconsistent==True)&b.check.str.match('C[1-69]')].iterrows():
    m=match(r,a)
    if m is None or m.empty or not m.inconsistent.any(): new.append({**r.to_dict(),'llm1':'absent' if (m is None or m.empty) else 'passed'})
n=pd.DataFrame(new);n.to_csv('out/flags_llm2_only.csv',index=False);print(n.groupby(['check','llm1']).size())
