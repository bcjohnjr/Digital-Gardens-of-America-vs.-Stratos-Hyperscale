import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
r=json.loads((P/'specialty_crops_v19.json').read_text()); rows=r['rows_per_site'];plt.rcParams.update({'font.size':12,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
f,axs=plt.subplots(2,1,figsize=(9,7),layout='constrained');a=axs[0];v=[x['net_usd']/1000 for x in rows];labs=['Lion’s mane / shiitake','Hot peppers','Lemon verbena','Chamomile','Lavender','Saffron','Honey'];a.barh(labs,v,color=['#287e78' if x>=0 else '#b15936' for x in v]);a.invert_yaxis();a.axvline(0,color='#444',lw=.8);a.set(xlim=(-13,98),xlabel='Annual net contribution (thousand USD per pilot site)');a.set_title('A  Central enterprise budgets',loc='left',weight='bold')
for i,x in enumerate(v):a.text(x+(1.3 if x>=0 else -1.3),i,f'{x:+.2f}',ha='left' if x>=0 else 'right',va='center',fontsize=11)
a=axs[1];names=['Lower sales / higher costs','Central','Higher sales / lower costs'];v=[z['annual_net_usd']/1e6 for z in r['scenarios'].values()];a.barh(names,v,color=['#b15936','#287e78','#6b9e91']);a.invert_yaxis();a.axvline(0,color='#444',lw=.8);a.set(xlim=(-2.3,5.4),xlabel='Incremental annual net contribution (million USD; 18 sites)');a.set_title('B  Joint scenario sensitivity',loc='left',weight='bold')
for i,x in enumerate(v):a.text(x+(.1 if x>=0 else -.1),i,f'{x:+.2f}',ha='left' if x>=0 else 'right',va='center')
for ext in ['png','pdf','tiff']:f.savefig(P/('FigS10_specialty_crops.'+ext),dpi=600 if ext=='tiff' else 180,bbox_inches='tight',**({'pil_kwargs':{'compression':'tiff_lzw'}} if ext=='tiff' else {}))
