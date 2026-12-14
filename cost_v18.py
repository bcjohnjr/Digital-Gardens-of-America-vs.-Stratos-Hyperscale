"""Four-year, service-equivalent cost ledger; all financial inputs are screening assumptions.
Run from any directory. No external data or network needed."""
import json,csv,math
from pathlib import Path
import orbital_model as om
P=Path(__file__).resolve().parent

def run():
 p=json.loads((P/'orbital_parameters.json').read_text()); d=json.loads((P/'dga_results.json').read_text()); n=json.loads((P/'dga_network_results.json').read_text()); a=json.loads((P/'lifecycle_parameters.json').read_text()); cfg=json.loads((P/'cost_v18_parameters.json').read_text()); e=d['economics']; g=n['gpus_total']; q=a['tokens_per_equivalent_gpu_second']; rate=p['schedule_fraction']*p['paid_occupancy']*8760; life=4; crf=om.crf(p['discount_rate'],life); hw=g*p['ground_hardware_usd_per_72']/72
 rev={k:v for k,v in e['revenue_usd'].items() if not k.startswith('compute lease')}; gross=e['cost_total']; rows=[]
 def add(name,scenario,hours,refresh,bus,launch,om_cost,net_cost,other,offset,retirement):
  annual=sum([refresh,bus,launch,om_cost,net_cost,other,retirement])-offset; tokens=hours*3600*q; f=1e12/tokens
  rows.append(dict(platform=name,scenario=scenario,life_y=life,annual_tokens=tokens,gpu_refresh_usd_y=refresh,spacecraft_refresh_usd_y=bus,launch_usd_y=launch,maintenance_usd_y=om_cost,network_usd_y=net_cost,other_cost_usd_y=other,retirement_usd_y=retirement,revenue_offset_usd_y=offset,annual_cost_usd=annual,gross_usd_per_trillion=(annual+offset)*f,net_usd_per_trillion=annual*f,refresh_usd_per_trillion=refresh*f))
 add('DGA','bundled net',g*rate*p['dga_availability'],hw*crf,0,0,hw*p['ground_hardware_om_fraction'],g*p['ground_network_annual_usd_per_gpu'],gross,sum(rev.values()),0)
 add('Stratos','matched',g*rate*p['stratos_availability'],hw*crf,0,0,hw*p['ground_hardware_om_fraction'],g*p['ground_network_annual_usd_per_gpu'],e['cost_usd']['data-centre capital (annuity) + O&M']+e['gas_energy_usd_per_mwh']*d['dga_annual']['facility_twh']*1e6,0,0)
 target=rows[0]['annual_tokens']/(3600*q)
 for name,s in p['scenarios'].items():
  t=om.thermal(p,s['eclipse']); live=om.survival_mean(s['annual_attrition'],life); hours_per_sat=p['gpu_per_satellite']*rate*live*s['path_availability']*s['relative_throughput']; sats=math.ceil(target/hours_per_sat); gpu=sats*p['orbital_hardware_usd_per_72']; bus=sats*p['orbital_bus_usd']; launch=sats*t['mass_kg']*s['launch_usd_kg']; retired=sats/life*cfg['deorbit_usd_per_satellite'][name]
  add('Starmind',name,sats*hours_per_sat,gpu*crf,bus*crf,launch*crf,(gpu+bus)*p['orbital_om_fraction'],sats*p['gateway_annual_usd_per_sat'],0,0,retired)
  rows[-1]['satellites']=sats
  rows[-1]['launch_parity_usd_kg']=(rows[1]['net_usd_per_trillion']*rows[-1]['annual_tokens']/1e12-(rows[-1]['annual_cost_usd']-launch*crf))/(sats*t['mass_kg']*crf)
 base=rows[1]['net_usd_per_trillion']
 for x in rows: x['premium_pct']=100*(x['net_usd_per_trillion']/base-1); x['premium_usd_per_trillion']=x['net_usd_per_trillion']-base; x['price_20pct_margin_usd_per_trillion']=x['net_usd_per_trillion']/.8
 market_kg=d['economics']['revenue_usd']['market seafood']/cfg['baseline_market_seafood_usd_per_kg']; salmon=[]
 for share in cfg['salmon_market_share']:
  for margin in cfg['salmon_incremental_margin_usd_per_kg']:
   inc=market_kg*share*margin; salmon.append(dict(share=share,incremental_net_margin_usd_per_raw_kg=margin,incremental_usd_y=inc,net_usd_per_trillion=rows[0]['net_usd_per_trillion']-inc*1e12/rows[0]['annual_tokens']))
 out=dict(rows=rows,existing_noncompute_sales=rev,annual_gross_dga_program_usd=gross,salmon=salmon,no_cannabis_revenue_net_usd_per_trillion=rows[0]['net_usd_per_trillion']+rev['Low Carbon Cannabis wholesale']*1e12/rows[0]['annual_tokens'],crf=crf,notes='Existing sales counted once; no speculative salmon or branding revenue in base. V1.9 headline carbon and cost cases both use four years. Deorbit service fees are assumptions, not vendor quotes.')
 (P/'cost_v18.json').write_text(json.dumps(out,indent=2)+'\n')
 fields=list(dict.fromkeys(k for row in rows for k in row));
 with (P/'cost_v18.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 return out
if __name__=='__main__':run()
