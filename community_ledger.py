"""V1.7 separate consequential comparison. No offsets deducted from product footprint."""
import json,csv,itertools
from pathlib import Path
P=Path(__file__).resolve().parent

def calculate(d,r,a,p):
    g=r['rows'][0]; cc=d['community_carbon']; items=cc['items_mt']; total=cc['total_mt']; sea=next(v for k,v in items.items() if k.startswith('Asparagopsis')); financed=sum(v for k,v in items.items() if k.startswith(('free biogas','free EVs','free hybrids')))
    gross=d['headline']['dga_carbon_mt']+ (g['total_t_y']-g['energy_t_y'])/1e6
    factor=1e18/g['annual_tokens']; cases={'full reported credit':total,'exclude financed credits':total-financed,'exclude Asparagopsis':total-sea,'exclude financed and Asparagopsis':total-financed-sea,'no credit':0}
    rows=[]
    for (name,credit),extra,uptake in itertools.product(cases.items(),[0,.1,.25,.5,1.0],[.5,.75,1.]):
        net=gross+extra-credit*uptake
        rows.append(dict(case=name,additional_program_mt_y=extra,credit_realization=uptake,gross_mt_y=gross,credit_mt_y=credit*uptake,net_mt_y=net,net_t_per_trillion=net*factor,break_even_extra_mt_y=credit*uptake-gross))
    main=[x for x in rows if x['additional_program_mt_y']==0 and x['credit_realization']==1]
    # Separate common-energy-factor rule for auxiliary electricity; terrestrial integrated generation remains unchanged.
    sens=[]
    for x in r['rows'][2:]:
        z=next(v for v in r['launch'] if v['scenario']==x['scenario']); base=a['ground_grid_kg_per_kwh']; rate=p['orbital_extra_manufacture_kgco2e_per_kg']; f=1e12/x['annual_tokens'];
        for grid,mfg,throughput in itertools.product([d['net_claim']['dga_it_kg_per_mwh']/1000,.4,.7],[15,30,60,100],[.8,1.]):
            adjusted=x['total_t_y']+(x['energy_t_y']+z['launches_y']*z['launch_lox_tco2e'])*(grid/base-1)+x['infrastructure_t_y']*(mfg/rate-1)
            sens.append(dict(scenario=x['scenario'],ground_grid_kg_kwh=grid,spacecraft_kgco2e_kg=mfg,relative_output_multiplier=throughput,t_per_trillion=adjusted*f/throughput,usd_per_trillion=x['usd_per_trillion']/throughput))
    benchmark=[dict(platform=x['platform'],scenario=x['scenario'],tokens_per_gpu_s=t,t_per_trillion=x['t_per_trillion']*1000/t,usd_per_trillion=x['usd_per_trillion']*1000/t) for x in r['rows'] for t in (160,1000)]
    benchmark += [dict(platform='DGA consequential',scenario=x['case'],tokens_per_gpu_s=t,t_per_trillion=x['net_t_per_trillion']*1000/t,usd_per_trillion=g['usd_per_trillion']*1000/t) for x in main for t in (160,1000)]
    return dict(gross_mt_y=gross,full_credit_mt_y=total,financed_credit_mt_y=financed,seaweed_mt_y=sea,main=main,credit_sensitivity=rows,orbital_sensitivity=sens,benchmark=benchmark)
def run():
    d,r,a,p=[json.loads((P/n).read_text()) for n in ('dga_results.json','lifecycle_results.json','lifecycle_parameters.json','orbital_parameters.json')]; out=calculate(d,r,a,p)
    (P/'community_ledger_v17.json').write_text(json.dumps(out,indent=2)+'\n')
    for key in ('credit_sensitivity','orbital_sensitivity','benchmark'):
        rows=out[key]
        with (P/(key+'_v17.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    return out
if __name__=='__main__':run()
