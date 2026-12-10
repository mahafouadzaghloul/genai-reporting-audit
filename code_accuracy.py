import json,glob,os,re,pandas as pd
def norm(x):
    if x is None: return None
    s=str(x).strip().replace('−','-').replace('–','-').replace(',','.').replace(' ','')
    s=re.sub(r'\(.*?\)','',s);s=re.sub(r'\*+$','',s)
    try: return round(float(s),4)
    except: return s.lower() or None
rows=[]
ctrl={'110','142','328','364','560','632','668','705','952','1061'}
for f in glob.glob('raw_v/rec*.json'):
    rec=os.path.basename(f)[3:-5]; v=json.load(open(f)); a=json.load(open(f'raw/rec{rec}.json'))
    for sa,sv in zip(a['samples'],v['samples']):
        ca,cv=sa.get('constructs') or [],sv.get('constructs') or []
        import difflib
        nm=lambda c: re.sub(r'[^a-z]','',(c.get('name') or '').lower())
        ab=lambda c: re.sub(r'[^a-z]','',(c.get('abbr') or '').lower())
        pairs=[]
        for x in ca:
            m=[y for y in cv if nm(y)==nm(x) or (ab(x) and ab(y)==ab(x))]
            if not m:
                b=difflib.get_close_matches(nm(x),[nm(y) for y in cv],1,0.8); m=[y for y in cv if b and nm(y)==b[0]]
            if m: pairs.append((x,m[0]))
        if pairs:
            for x,y in pairs:
                for k in ('alpha','cr','ave'):
                    if x.get(k) is not None and y.get(k) is not None: rows.append((rec,'construct_'+k,norm(x[k])==norm(y[k]),x[k],y[k]))
                la=[i.get('loading') for i in x.get('items') or []]; lv=[i.get('loading') for i in y.get('items') or []]
                if len(la)==len(lv):
                    for p,q in zip(la,lv):
                        if p is not None and q is not None: rows.append((rec,'loading',norm(p)==norm(q),p,q))
        pa,pv=sa.get('paths') or [],sv.get('paths') or []
        if pa and pv:
            # match by order when equal length else skip
            pk=lambda p: re.sub(r'^h\d+[a-z]?','',re.sub(r'[^a-z0-9]','',(p.get('path') or '').lower()))
            from collections import Counter
            ca_=Counter(pk(p) for p in pa); cv_=Counter(pk(p) for p in pv)
            dv={pk(y):y for y in pv if cv_[pk(y)]==1}
            for x in pa:
                y=dv.get(pk(x)) if ca_[pk(x)]==1 else None
                if y is None: continue
                if True:
                    for k in ('beta','t','p'):
                        if x.get(k) is not None and y.get(k) is not None: rows.append((rec,'path_'+k,norm(x[k])==norm(y[k]),x[k],y[k]))
d=pd.DataFrame(rows,columns=['rec','field','agree','llm1','llm2']);d['control']=d.rec.isin(ctrl)
d.to_csv('out/transcription_agreement.csv',index=False)
print(d.groupby('field').agree.agg(['count','mean']));print('overall',d.agree.mean(),len(d),d.rec.nunique());print('controls',d[d.control].agree.mean(),d.control.sum())
print(d[~d.agree].head(30).to_string())
