import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
P=Path(__file__).resolve().parent
r=json.loads((P/'cost_v18.json').read_text()); rows=r['rows']; labs=['DGA (bundled)','Stratos (matched)','Starmind favorable','Starmind central','Starmind stress']; y=np.arange(5)
plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
fig,axs=plt.subplots(2,1,figsize=(10,8),layout='constrained');ax=axs[0];left=np.zeros(5)
for k,l,c in [('gpu_refresh_usd_y','GPU refresh','#487b9b'),('spacecraft_refresh_usd_y','Spacecraft refresh','#9a7ab1'),('launch_usd_y','Launch','#b86e4f'),('retirement_usd_y','Retirement service','#777777'),('maintenance_usd_y','Maintenance','#8ba5b4'),('network_usd_y','Networking / gateways','#b8a47a'),('other_cost_usd_y','Facility, energy and bundled services','#5b927d')]:
 v=np.array([z[k]*1e6/z['annual_tokens'] for z in rows]);ax.barh(y,v,left=left,label=l,color=c,height=.55);left+=v
net=np.array([z['net_usd_per_trillion']/1e6 for z in rows]);ax.scatter(net,y,color='black',marker='|',s=350,linewidth=2,zorder=3,label='Net after sales');
for i,(g,n) in enumerate(zip(left,net)):ax.text(g+.08,i,f'{n:.3f}',va='center',fontsize=12)
ax.set(yticks=y,yticklabels=labs,xlabel='Million USD per trillion delivered tokens',xlim=(0,6.1));ax.invert_yaxis();ax.set_title('A  Four-year capital recovery and service delivery',loc='left',weight='bold');ax.legend(loc='lower center',bbox_to_anchor=(.5,1.08),ncol=2,frameon=False,fontsize=10);ax.grid(axis='x',alpha=.15)
ax=axs[1];prem=[z['premium_pct'] for z in rows];ax.barh(y,prem,color=['#287e78','#b15936','#8394ab','#536e93','#263a58'],height=.55);ax.axvline(0,color='black',lw=.8);ax.set(yticks=y,yticklabels=labs,xlabel='Net cost premium relative to Stratos (%)',xlim=(-65,550));ax.invert_yaxis();ax.set_title('B  Premium for the same delivered service',loc='left',weight='bold');ax.grid(axis='x',alpha=.15)
for i,v in enumerate(prem):ax.text(v+(9 if v>=0 else -9),i,f'{v:+.1f}%' if v else '0%',ha='left' if v>=0 else 'right',va='center')
for ext in ['pdf','png','tiff']:fig.savefig(P/f'Fig2_four_year_cost.{ext}',dpi=600 if ext=='tiff' else 180,bbox_inches='tight',**({'pil_kwargs':{'compression':'tiff_lzw'}} if ext=='tiff' else {}))
