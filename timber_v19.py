"""DGA building material and end-of-life storage sensitivity. No external dependencies.
Gross wood stock is not a verified removal. All amounts annualized over shell life.
"""
import csv,json,itertools
from pathlib import Path
P=Path(__file__).resolve().parent

def load(name): return json.loads((P/name).read_text())
def run():
    g=load('lifecycle_results.json')['rows'][0]; ledger=load('community_ledger_v17.json'); cfg=load('timber_v19_parameters.json'); a=cfg['compute']; life=a['life_y']; area=a['area_m2']; base=g['total_t_y']; tok=g['annual_tokens']; f=1e12/tok
    steel=area*a['steel_kgco2e_m2']/1000; hybrid=area*a['hybrid_kgco2e_m2']/1000
    assert steel/life<=g['infrastructure_t_y']
    saved=(steel-hybrid)/life
    mass=area*a['wood_m3_m2']*cfg['density_dry_t_m3']; stock=mass*cfg['carbon_fraction']*44/12
    rows=[]
    for retention,additionality,eligible in itertools.product(cfg['retention'],cfg['additionality'],cfg['eligible_fraction']):
        # Additionality factor is a proxy for incremental forest+storage stock vs counterfactual, not a forest LCA.
        cost=mass*eligible*cfg['vault_emissions_kgco2e_dry_t']/1000/life
        durable=stock*eligible*retention*additionality/life
        # Extra warming of uncaptured biogenic methane relative to CO2, if loss occurs; central assumption zero.
        methane=stock*eligible*(1-retention)*cfg['loss_carbon_as_uncaptured_methane']*12/44*16/12*(cfg['biogenic_methane_gwp100']-44/16)/life
        gross=base-saved+cost+methane
        rows.append(dict(retention=retention,additionality=additionality,eligible=eligible,stock_tco2=stock,annualized_durable_t=durable,vault_emissions_t_y=cost,methane_extra_t_y=methane,compute_gross_t_per_trillion=gross*f,compute_storage_adjusted_t_per_trillion=(gross-durable)*f,community_storage_adjusted_t_per_trillion=(ledger['main'][0]['net_mt_y']*1e6-saved+cost+methane-durable)*f,net_storage_benefit_t_y=durable-cost-methane))
    ideal=next(x for x in rows if x['retention']==1 and x['additionality']==1 and x['eligible']==1)
    ag=[]
    for x in csv.DictReader((P/'timber_agriculture_inputs.csv').read_text().splitlines()):
        area2=float(x['total_floor_m2'])*float(x['eligible_fraction']); life2=float(x['allocation_y']); v=cfg['ag_wood_m3_eligible_m2'][x['building']]; m=area2*v*cfg['density_dry_t_m3']; st=m*cfg['carbon_fraction']*44/12; burden=m*cfg['vault_emissions_kgco2e_dry_t']/1000/life2
        ag.append(dict(building=x['building'],eligible_area_m2=area2,wood_volume_m3=area2*v,dry_wood_t=m,stock_tco2=st,life_y=life2,annual_shell_saving_t=float(x['saving_t_y']),annualized_ideal_storage_t=st/life2,vault_emissions_t_y=burden,combined_annualized_saving_t=float(x['saving_t_y'])+st/life2-burden))
    comparisons=[]
    c=ledger['full_credit_mt_y']*1e6; gross=ledger['gross_mt_y']*1e6; ss=ideal['net_storage_benefit_t_y']; other=load('lifecycle_results.json')['rows'][2:]; targets={x['scenario']:x['t_per_trillion'] for x in other}; targets['central clean grid']=next(x['t_per_trillion'] for x in ledger['orbital_sensitivity'] if x['scenario']=='central' and x['ground_grid_kg_kwh']<.1 and x['spacecraft_kgco2e_kg']==15 and x['relative_output_multiplier']==1)
    for k,target in targets.items():
        for name,delta in [('existing',0),('timber only',saved),('timber plus ideal storage',saved+ss)]:
            comparisons.append(dict(orbital_case=k,dga_case=name,orbital_t_per_trillion=target,credit_fraction_threshold=max(0,(gross-delta-target/f)/c)))
    result=dict(baseline_compute_t_per_trillion=base*f,baseline_community_t_per_trillion=ledger['main'][0]['net_t_per_trillion'],steel_shell_t=steel,hybrid_shell_t=hybrid,annual_shell_saving_t=saved,dry_wood_t=mass,wood_volume_m3=area*a['wood_m3_m2'],stock_tco2=stock,ideal=ideal,annual_total_benefit_t=saved+ss,compute_timber_only_t_per_trillion=(base-saved)*f,community_timber_only_t_per_trillion=(ledger['main'][0]['net_mt_y']*1e6-saved)*f,annual_community_ideal_net_t=ideal['community_storage_adjusted_t_per_trillion']/f,agriculture=ag,sensitivity=rows,thresholds=comparisons,notes='Ideal 100% retention/eligibility/additionality is an upper-bound assumption, not a verified removal. Agriculture excluded from headline; no double counting of existing food LCA or stored carbon. No cost credit or carbon price assumed; vault cost sensitivity separate.',vault_cost_sensitivity=[dict(usd_dry_t=v,annual_usd=mass*v/life,usd_per_trillion=mass*v/life*f) for v in cfg['vault_cost_usd_dry_t']])
    (P/'timber_v19.json').write_text(json.dumps(result,indent=2)+'\n')
    for name,data in [('timber_storage_sensitivity',rows),('timber_agriculture_v19',ag),('credit_threshold_v19',comparisons)]:
        with (P/(name+'.csv')).open('w',newline='') as h:
            w=csv.DictWriter(h,fieldnames=data[0]);w.writeheader();w.writerows(data)
    return result
if __name__=='__main__':run()
