"""Reproducible service-equivalent scenario extension. All inputs are local.
No implied measured token benchmark, source sound-power level, or vendor LCA."""
import csv,json,math
from pathlib import Path
import orbital_model as om
P=Path(__file__).resolve().parent

def load(f): return json.loads((P/f).read_text())
def write(f,rows):
    with (P/f).open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def level(*terms): return 10*math.log10(sum(10**(x/10) for x in terms))
def run():
    a=load('lifecycle_parameters.json'); p=load('orbital_parameters.json'); d=load('dga_results.json'); n=load('dga_network_results.json'); r=om.run()
    g=n['gpus_total']; kw=d['dga_annual']['facility_mw']*1000; rows=[]; launch=[]
    for x in r['comparison']:
        name=x['platform']; s=x['scenario']; life=4; orbit=name.startswith('Space'); op=0; hw=0; infra=0; dep=0; reentry=0; ground=0; end=0
        if not orbit:
            op=d['net_claim']['dga_it_mt' if name=='Digital Gardens' else 'stratos_same_service_it_mt']*1e6
            hw=g*p['ground_hardware_tco2e_per_gpu']/life
            infra=kw*a['ground_facility_embodied_t_per_kw']/a['ground_facility_life_y']
            if name=='Stratos-type':infra+=kw*a['gas_plant_embodied_t_per_kw']/a['gas_plant_life_y']
            ground=g*a['ground_network_embodied_t_per_gpu_y'];end=g*a['ground_hardware_disposal_t_per_gpu']/life
        else:
            z=r['orbital'][s]; life=p['scenarios'][s]['life_y']; sats=z['satellites']; mass=z['mass_t']; flights=z['replacement_launches_per_year']; fuel=a['launch_methane_kg'][s];
            hw=z['shared_hardware_mt']*1e6;infra=z['manufacture_extra_mt']*1e6
            direct=fuel*2.75/1000; upstream=fuel*a['launch_upstream_kgco2e_per_kg']/1000; lox=a['launch_lox_kg']*a['lox_kwh_kg']*a['ground_grid_kg_per_kwh']/1000
            dep=flights*(direct+upstream+lox+a['rocket_and_pad_allocated_t_per_launch']);op=sats*a['orbital_ground_kw_per_sat']*8760*a['ground_grid_kg_per_kwh']/1000
            ground=sats*a['orbital_ground_embodied_t_per_sat_y'];reentry=mass/life*a['satellite_oxidized_carbon_mass_fraction']*44/12;end=sats/life*a['deorbit_ground_t_per_sat']
            launch.append(dict(scenario=s,life_y=life,satellites=sats,mass_t=mass,launches_y=flights,launches_initial=z['initial_launches'],retired_mass_t_y=mass/life,alumina_screen_t_y=mass/life*a['satellite_aluminum_fraction']*a['aluminum_oxidized_fraction']*102/54,launch_direct_co2_t=direct,launch_upstream_tco2e=upstream,launch_lox_tco2e=lox,launch_rocket_pad_tco2e=a['rocket_and_pad_allocated_t_per_launch'],direct_reentry_co2_t_y=reentry,unquantified='BC, high-altitude H2O, NOx, metal aerosols, ozone and debris; no GWP assigned'))
        parts=dict(energy_t_y=op,hardware_t_y=hw,infrastructure_t_y=infra,launch_t_y=dep,ground_network_t_y=ground,reentry_t_y=reentry,disposal_t_y=end)
        total=sum(parts.values()); hours=x['paid_equiv_gpu_h']; tokens=hours*3600*a['tokens_per_equivalent_gpu_second']; factor=1e12/tokens
        rows.append(dict(platform=name,scenario=s,life_y=life,annual_tokens=tokens,**parts,total_t_y=total,cohort_t=total*life,cohort_tokens=tokens*life,t_per_trillion=total*factor,usd_per_trillion=x['annual_cost_usd']*factor,price_20pct_margin_per_trillion=x['annual_cost_usd']*factor/.8,availability_assumed=x['availability'],mean_live_fraction=x['mean_live_fraction'],**{k.replace('_t_y','_t_per_trillion'):v*factor for k,v in parts.items()}))
    for x in rows:x['cost_premium_pct']=100*(x['usd_per_trillion']/rows[1]['usd_per_trillion']-1)
    token_rows=[dict(platform=x['platform'],scenario=x['scenario'],tokens_per_gpu_s=t,t_per_trillion=x['t_per_trillion']*a['tokens_per_equivalent_gpu_second']/t,usd_per_trillion=x['usd_per_trillion']*a['tokens_per_equivalent_gpu_second']/t) for x in rows for t in a['token_sensitivity']]
    # Heat: annual direct air discharge is not avoided heat. All recovered heat eventually dissipates elsewhere.
    ann=d['dga_annual']; rej=d['heat_rejection_v16']; nodes=list(csv.DictReader((P/'dga_node_rejection.csv').read_text().splitlines())); comm={x['community']:float(x['facility_mw']) for x in csv.DictReader((P/'dga_communities.csv').read_text().splitlines())};
    heat=[]; air_twh=ann['air_side_heat_twh']+rej['dryers_twh']+rej['drycooler_twh']; biggest=max(nodes,key=lambda x:comm[x['community']]); bmw=comm[biggest['community']]; bq=bmw*.85*.25+(float(biggest['dryers_twh'])+float(biggest['drycooler_twh']))*1e6/8760
    for arch,q,w in [('DGA largest node',bq,a['dga_plume_width_m']),('Stratos matched',ann['facility_twh']*1e6/8760/.57,a['stratos_plume_width_m']),('Stratos 7.5 GW full load',7500/.57,a['stratos_plume_width_m']),('Stratos 9 GW full load',9000/.57,a['stratos_plume_width_m']),('Orbital compute in orbit',0,a['stratos_plume_width_m'])]:
        for case,z in a['mixing_cases'].items():
            dt=q*1e6/(a['air_density_kg_m3']*a['air_cp_j_kg_k']*z['wind_m_s']*z['mixing_height_m']*w)
            heat.append(dict(platform=arch,case=case,heat_mw=q,width_m=w,wind_m_s=z['wind_m_s'],height_m=z['mixing_height_m'],delta_c=dt,delta_f=dt*1.8))
    noise=[]
    for dist in a['ground_distance_m']:
        for arch,mw in [('DGA mean node',kw/1000/18),('DGA largest node',bmw),('Stratos matched',kw/1000),('Stratos 7.5 GW',7500)]:
            scale=10*math.log10(mw/100); loss=10*math.log10(2*math.pi*dist**2)
            if arch.startswith('DGA'):
                pump=a['noise_100mw_dga_pumps_lwa_db']; fan=a['noise_100mw_dga_fans_lwa_db']; backup=a['dga_backup_lwa_per_100mw_db']; lwa=level(pump,fan+10*math.log10(a['dga_fan_duty']),backup+10*math.log10(a['dga_backup_duty'])); full=level(pump,fan,backup)
            else:lwa=full=level(a['noise_100mw_stratos_cooling_lwa_db'],a['noise_100mw_gas_lwa_db'])
            noise.append(dict(platform=arch,distance_m=dist,source_only_leq_dba=lwa+scale-loss,all_sources_on_dba=full+scale-loss))
    rocket_noise=[]
    for v in launch:
        for pads in a['launch_pad_counts']:
            for sel in a['launch_sel_at_10km_dba']:
                count=v['launches_y']/pads; leq=sel+10*math.log10(count/(365*86400)); dnl=leq+10*math.log10(1+9*a['launch_night_fraction']);rocket_noise.append(dict(scenario=v['scenario'],pads=pads,launches_per_pad_y=count,sel_dba_at_10km=sel,annual_leq_dba=leq,dnl_dba=dnl))
    for fn,records in [('lifecycle_tokens.csv',rows),('token_sensitivity.csv',token_rows),('orbital_atmosphere.csv',launch),('heat_island_screen.csv',heat),('ground_noise_screen.csv',noise),('launch_noise_screen.csv',rocket_noise)]:write(fn,records)
    result=dict(rows=rows,launch=launch,heat=heat,noise=noise,rocket_noise=rocket_noise,dga_direct_air_twh=air_twh,dga_largest_node=biggest['community'],dga_largest_node_direct_air_mw=bq,central_orbital=r['orbital']['central'])
    (P/'lifecycle_results.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
    run()
    import community_ledger
    community_ledger.run()
