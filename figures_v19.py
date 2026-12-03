import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
P=Path(__file__).resolve().parent
r=json.loads((P/'lifecycle_results.json').read_text()); l=json.loads((P/'community_ledger_v17.json').read_text()); t=json.loads((P/'timber_v19.json').read_text())
plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'axes.labelsize':12,'figure.facecolor':'white'})
def save(fig,name):
 for ext in ['pdf','png','tiff']:
  fig.savefig(P/(name+'.'+ext),dpi=600 if ext=='tiff' else 180,bbox_inches='tight',pad_inches=.15,**({'pil_kwargs':{'compression':'tiff_lzw'}} if ext=='tiff' else {}))
 plt.close(fig)
colors=['#287e78','#b15936','#8394ab','#536e93','#263a58']; labs=['DGA','Stratos matched','Starmind favorable','Starmind central','Starmind stress']
fig,axs=plt.subplots(2,1,figsize=(10,10),layout='constrained'); ax=axs[0]; y=np.arange(5); left=np.zeros(5)
for key,lab,c in [('energy','Operating energy','#d58d57'),('hardware','Compute hardware','#4f7b9b'),('infrastructure','Infrastructure / spacecraft','#7c9c89'),('launch','Rocket deployment','#aa6371'),('ground_network','Ground network','#b4a1c9'),('reentry','Re-entry CO₂','#575761'),('disposal','Other end-of-life','#b9b9b9')]:
 v=np.array([x[key+'_t_per_trillion'] for x in r['rows']]); ax.barh(y,v,left=left,label=lab,color=c,height=.56); left+=v
for i,v in enumerate(left):ax.text(v+3,i,f'{v:.1f}',va='center',weight='bold')
ax.set(yticks=y,yticklabels=labs,xlim=(0,290),xlabel='t CO₂e per trillion delivered tokens');ax.invert_yaxis();ax.set_title('A  Compute life-cycle inventory (four-year refresh)',loc='left',weight='bold');ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,1.08),fontsize=10,frameon=False);ax.grid(axis='x',alpha=.15)
ax=axs[1];names=['DGA: full reported credit','DGA: exclude financed credits','DGA: exclude Asparagopsis','DGA: exclude both','DGA: no credit','DGA: full credit + protected timber','DGA: full credit + ideal wood storage']+labs[1:];vals=[z['net_t_per_trillion'] for z in l['main']]+[t['community_timber_only_t_per_trillion'],t['ideal']['community_storage_adjusted_t_per_trillion']]+[z['t_per_trillion'] for z in r['rows'][1:]];y=np.arange(len(names));ax.barh(y,vals,color=['#287e78']*5+['#6b9e91','#156b53']+colors[1:],height=.65);ax.axvline(0,color='#333333',lw=.8);ax.set(yticks=y,yticklabels=names,xlabel='t CO₂e per trillion tokens (relative to common baseline)',xlim=(-70,290));ax.invert_yaxis();ax.grid(axis='x',alpha=.15);ax.set_title('B  Consequential comparison and conditional storage',loc='left',weight='bold');
for j,v in enumerate(vals):ax.text(v+(3 if v>=0 else -3),j,f'{v:.1f}',va='center',ha='left' if v>=0 else 'right',fontsize=11,weight='bold')
save(fig,'Fig1_token_lifecycle')
fig,axs=plt.subplots(2,1,figsize=(9,7),layout='constrained');ax=axs[0];names=['Conventional shell','Protected hybrid timber'];v=[t['steel_shell_t']/1000,t['hybrid_shell_t']/1000];ax.barh(range(2),v,color=['#8093a2','#287e78'],height=.5);ax.set(yticks=range(2),yticklabels=names,xlabel='kt CO₂e per building cohort',xlim=(0,510));ax.invert_yaxis();ax.bar_label(ax.containers[0],fmt='%.1f',padding=5);ax.set_title('A  Gross construction inventory (no wood storage credit)',loc='left',weight='bold');ax.grid(axis='x',alpha=.15)
ax=axs[1];names=['Avoided shell emissions','Ideal durable wood stock / 20 y','Vault operations emissions','Combined annualized benefit'];v=[t['annual_shell_saving_t']/1000,t['ideal']['annualized_durable_t']/1000,-t['ideal']['vault_emissions_t_y']/1000,t['annual_total_benefit_t']/1000];ax.barh(range(4),v,color=['#287e78','#6b9e91','#b15936','#156b53'],height=.5);ax.axvline(0,color='#444',lw=.8);ax.set(yticks=range(4),yticklabels=names,xlabel='kt CO₂e per year (annualized over 20 years)',xlim=(-1.5,17));ax.invert_yaxis();ax.set_title('B  Separate ideal end-of-life storage scenario',loc='left',weight='bold');ax.grid(axis='x',alpha=.15)
for i,x in enumerate(v):ax.text(x+(.2 if x>=0 else -.2),i,f'{x:.2f}',ha='left' if x>=0 else 'right',va='center')
save(fig,'FigS9_timber_storage')
