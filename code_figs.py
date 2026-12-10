import pandas as pd,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#999','axes.labelcolor':'#333','xtick.color':'#555','ytick.color':'#333'})
cols={'PLS-SEM':'#257de0','CB-SEM':'#f47230','Regression/other':'#00b894'}
av=pd.read_csv('out/table_availability.csv',index_col=0)*100
lab={'A1_correlations':'Correlation matrix','A2_reliability':'Reliability for all constructs','A3_loadings':'Item loadings','A4_items':'Item wording','A5_N':'Sample size','A6_inference':'Inference for every path','A7_cmb':'Common-method bias assessed'}
order=av['all'].sort_values().index
fig,ax=plt.subplots(figsize=(7.4,4.8));h=0.25
import numpy as np;y=np.arange(len(order))
n={'PLS-SEM':34,'CB-SEM':25,'Regression/other':23}
for i,m in enumerate(['PLS-SEM','CB-SEM','Regression/other']):
    ax.barh(y+(i-1)*h,av.loc[order,m],height=h-0.03,color=cols[m],label=f'{m} (n = {n[m]})')
ax.set_yticks(y);ax.set_yticklabels([lab[o] for o in order]);ax.set_xlim(0,100);ax.set_xlabel('Reports providing the information (%)')
ax.grid(axis='x',color='#e5e5e5',lw=0.8);ax.set_axisbelow(True);ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(0.45,1.0),ncol=3,fontsize=8.5)
for yy,o in zip(y,order): ax.text(101,yy,f"{av.loc[o,'all']:.0f}%",va='center',fontsize=9,color='#333')
pass
plt.tight_layout();plt.savefig('out/Figure2_availability.png',dpi=300);plt.close()
T=pd.read_csv('out/table_consistency.csv')
names={'C1_CR':'Composite reliability\nnot reproducible','C2_AVE':'AVE not reproducible','C3_p_t':'p-value inconsistent\nwith t','C4_PSD':'Correlation matrix\nnot admissible','C5_FL':'Fornell–Larcker claim\ncontradicted','C6_HTMT':'HTMT > 1 or ≥ .90\nwith validity claim','C7_N':'Conflicting sample\nsizes','C9_impossible':'Impossible value'}
T=T.sort_values('pct_reports')
fig,ax=plt.subplots(figsize=(7.2,4.4))
ax.barh(range(len(T)),T.pct_reports,color='#257de0',height=0.6)
ax.set_yticks(range(len(T)));ax.set_yticklabels([names[c] for c in T.check],fontsize=9)
for i,(_,r) in enumerate(T.iterrows()): ax.text(r.pct_reports+0.8,i,f"{r.reports_inconsistent}/{r.reports_checkable} ({r.pct_reports:.0f}%)",va='center',fontsize=9,color='#333')
ax.set_xlim(0,50);ax.set_xlabel('Checkable reports with at least one confirmed inconsistency (%)');ax.grid(axis='x',color='#e5e5e5',lw=0.8);ax.set_axisbelow(True)
plt.tight_layout();plt.savefig('out/Figure3_inconsistencies.png',dpi=300);plt.close()
# Figure 1 flow
fig,ax=plt.subplots(figsize=(7.2,5.2));ax.axis('off')
def box(x,y,w,h,t,fc='#f3f6fb'):
    ax.add_patch(plt.Rectangle((x,y),w,h,fc=fc,ec='#555',lw=0.9));ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=8.6,wrap=True)
def arr(x1,y1,x2,y2): ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='->',color='#555',lw=0.9))
box(.03,.86,.94,.11,'Full-text reports assessed in the meta-analysis (PRISMA 2020)\n82 reports, 94 samples (64 included, 18 excluded at full text)')
box(.03,.67,.94,.11,'Tables re-opened from the published article and transcribed verbatim (LLM-1)\n82 reports; 0 blocked; 2 partial')
box(.03,.48,.94,.11,'Availability checks A1–A7 (82 reports)\nConsistency checks C1–C9 computed (76 reports with ≥ 1 applicable check)')
box(.03,.29,.94,.11,'Flagged values: 219 in 27 reports\nBlind re-transcription of flagged tables + 10 random control reports (LLM-2)')
box(.03,.08,.94,.13,'Confirmed inconsistencies: 166 in 27 reports\n(both transcriptions agree; 6 N conflicts judged from quoted context)\nExcluded: 44 values from one transcription error, 14 not verifiable (source ambiguous)')
for y in (.86,.67,.48,.29): arr(.5,y,.5,y-.08+0.0)
plt.savefig('out/Figure1_flow.png',dpi=300,bbox_inches='tight');plt.close()
