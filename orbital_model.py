"""Three-platform prospective screening. Run from any directory; no network needed."""
import csv, json, math
from pathlib import Path
P=Path(__file__).resolve().parent
SIGMA=5.670374419e-8
C=299792.458

def crf(r,n): return r/(1-(1+r)**-n)
def survival_mean(f,y):
    if f==0:return 1.
    h=-math.log1p(-f)
    return -math.expm1(-h*y)/(h*y)
def radiator(q_kw,t,em,absorbed,faces):
    flux=faces*(em*SIGMA*t**4-absorbed)
    if flux<=0:raise ValueError('nonpositive net radiation')
    return q_kw*1000/flux

def thermal(p,eclipse):
    q=p['compute_kw_average']*(1+p['aux_fraction']); peak=p['compute_kw_peak']*(1+p['aux_fraction'])
    solar=q*1000*((1-eclipse)+eclipse/p['battery_roundtrip'])/((1-eclipse)*p['solar_bol_w_m2']*p['solar_eol_fraction'])
    battery=q*eclipse*p['orbit_period_h']/(p['battery_dod']*p['battery_discharge_eff'])
    rad=radiator(q,p['radiator_temperature_k'],p['emissivity']*p['radiator_eol_emissivity_fraction'],p['absorbed_w_m2_side'],p['radiator_faces'])
    peak_rad=radiator(peak,p['radiator_temperature_k'],p['emissivity']*p['radiator_eol_emissivity_fraction'],p['absorbed_w_m2_side'],p['radiator_faces'])
    mass=max(1000*p['compute_kw_peak']/p['vendor_peak_kw_per_t'],solar*p['solar_kg_m2']+rad*p['radiator_kg_m2']+p['compute_kg']+p['bus_kg']+1000*battery/p['battery_wh_kg'])
    return dict(heat_kw=q,solar_m2=solar,battery_kwh=battery,radiator_m2=rad,peak_radiator_m2=peak_rad,mass_kg=mass,solar_nameplate_kw=solar*p['solar_bol_w_m2']/1000)

def run():
    p=json.loads((P/'orbital_parameters.json').read_text()); d=json.loads((P/'dga_results.json').read_text()); n=json.loads((P/'dga_network_results.json').read_text())
    g=n['gpus_total']; r=p['discount_rate']; e=d['economics']; a=d['dga_annual']; net=d['net_claim']; rate=p['schedule_fraction']*p['paid_occupancy']*8760
    hw=g*p['ground_hardware_usd_per_72']/72
    common=hw*(crf(r,p['ground_hardware_life_y'])+p['ground_hardware_om_fraction'])+g*p['ground_network_annual_usd_per_gpu']
    dga_net=e['cost_total']-(e['revenue_total']-e['revenue_usd']['compute lease (IT kW)'])
    # Gas energy at matched facility demand, not full DGA service demand; common shell proxy.
    gas=e['gas_energy_usd_per_mwh']*a['facility_twh']*1e6
    ground_carbon=g*p['ground_hardware_tco2e_per_gpu']/p['ground_hardware_life_y']/1e6
    rows=[]
    for name,cost,carbon,av in [('Digital Gardens',dga_net+common,net['dga_it_mt']+ground_carbon,p['dga_availability']),('Stratos-type',e['cost_usd']['data-centre capital (annuity) + O&M']+gas+common,net['stratos_same_service_it_mt']+ground_carbon,p['stratos_availability'])]:
        hours=g*rate*av
        rows.append(dict(platform=name,scenario='central',installed_gpus=g,availability=av,mean_live_fraction=1,relative_throughput=1,paid_equiv_gpu_h=hours,annual_cost_usd=cost,usd_per_gpu_h=cost/hours,partial_carbon_mt=carbon,kg_per_gpu_h=carbon*1e9/hours,launch_carbon_mt=0))
    target=rows[0]['paid_equiv_gpu_h']; sats0=math.ceil(g/p['gpu_per_satellite']); details={}
    for name,s in p['scenarios'].items():
        t=thermal(p,s['eclipse']); live=survival_mean(s['annual_attrition'],s['life_y']); av=s['path_availability']; perf=s['relative_throughput'];
        sats=math.ceil(target/(p['gpu_per_satellite']*rate*live*av*perf)); hours=sats*p['gpu_per_satellite']*rate*live*av*perf
        launch=sats*t['mass_kg']*s['launch_usd_kg']; vehicle=sats*(p['orbital_hardware_usd_per_72']+p['orbital_bus_usd']); cost=(vehicle+launch)*crf(r,s['life_y'])+vehicle*p['orbital_om_fraction']+sats*p['gateway_annual_usd_per_sat']
        slots=int(s['payload_kg']//t['mass_kg']); flights=math.ceil(sats/slots); annual_flights=flights/s['life_y']; launch_co2=annual_flights*(p['methane_kg_per_launch']*(44/16+p['methane_upstream_kgco2e_per_kg'])/1000+p['rocket_other_tco2e_per_launch'])/1e6
        shared=sats*p['gpu_per_satellite']*p['ground_hardware_tco2e_per_gpu']/s['life_y']/1e6
        extra=sats*max(0,t['mass_kg']-p['compute_kg'])*p['orbital_extra_manufacture_kgco2e_per_kg']/1000/s['life_y']/1e6
        carbon=launch_co2+shared+extra
        rows.append(dict(platform='SpaceXAI / Starmind',scenario=name,installed_gpus=sats*p['gpu_per_satellite'],availability=av,mean_live_fraction=live,relative_throughput=perf,paid_equiv_gpu_h=hours,annual_cost_usd=cost,usd_per_gpu_h=cost/hours,partial_carbon_mt=carbon,kg_per_gpu_h=carbon*1e9/hours,launch_carbon_mt=launch_co2))
        fixed=vehicle*crf(r,s['life_y'])+vehicle*p['orbital_om_fraction']+sats*p['gateway_annual_usd_per_sat']; threshold={rr['platform']:(rr['usd_per_gpu_h']*hours-fixed)/(sats*t['mass_kg']*crf(r,s['life_y'])) for rr in rows[:2]}
        details[name]={**t,'satellites':sats,'satellites_same_gpu_count':sats0,'total_solar_km2':sats*t['solar_m2']/1e6,'total_radiator_km2':sats*t['radiator_m2']/1e6,'mass_t':sats*t['mass_kg']/1000,'initial_launches':flights,'replacement_launches_per_year':annual_flights,'satellites_per_launch':slots,'replacement_mass_t_y':sats*t['mass_kg']/1000/s['life_y'],'launch_carbon_mt':launch_co2,'manufacture_extra_mt':extra,'shared_hardware_mt':shared,'launch_price_parity_usd_kg':threshold,'fleet_1m_replacement_launches_y':math.ceil(1e6/slots)/s['life_y'],'fleet_1m_mass_t_y':1e6*t['mass_kg']/1000/s['life_y']}
    for row in rows:
        row['premium_vs_stratos_pct']=100*(row['usd_per_gpu_h']/rows[1]['usd_per_gpu_h']-1)
        row['matched_carbon_mt']=row['kg_per_gpu_h']*target/1e9
        row['price_20pct_margin_usd_per_gpu_h']=row['usd_per_gpu_h']/0.8
    # Propagation only: terrestrial representative distances; orbital four ground-space legs plus optical path, no congestion.
    latency=[]
    for h in [500,550,1002]:
        for extra in [0,1000,5000]:
            for legs in [2,4]:latency.append(dict(altitude_km=h,ground_space_legs=legs,optical_extra_round_trip_km=extra,ideal_rtt_ms=1000*(legs*h+extra)/C))
    tr=p['training']; step=6*tr['active_params']*tr['batch_tokens']/(g*tr['gpu_peak_pflops']*1e15*tr['mfu']); ideal=tr['train_flop']/(g*tr['gpu_peak_pflops']*1e15*tr['mfu'])/86400
    training=[]
    for b in tr['optical_cut_tbps']:
        # Optimistic full-vector ring factor ~2; cut is aggregate usable bandwidth, not individual link speed.
        comm=2*tr['parameters']*tr['gradient_bytes']*8/(b*1e12)+tr['satellite_worker_rtt_ms']/1000
        exposed=max(0,comm-tr['overlap_fraction']*step)
        inner=6*tr['active_params']*tr['local_tokens_per_gpu']/(tr['gpu_peak_pflops']*1e15*tr['mfu'])
        outer=2*tr['parameters']*tr['outer_gradient_bytes']*8/(b*1e12)+tr['satellite_worker_rtt_ms']/1000
        for k in tr['outer_sync_steps']:
            training.append(dict(optical_cut_tbps=b,outer_steps=k,sync_comm_s=comm,sync_efficiency=step/(step+exposed),sync_days=ideal*(step+exposed)/step,outer_comm_s=outer,outer_no_overlap_efficiency=k*inner/(k*inner+outer),outer_ideal_overlap_efficiency=min(1,k*inner/outer),ideal_days=ideal))
    out=dict(assumption_note=p['scope'],comparison=rows,orbital=details,latency=latency,training=training,reference_gpu_h=target,ground_hardware_cost_annual=common,community_program_increment_usd_per_gpu_h=e['free_services_cost_usd']/target,community_net_subsidy_usd_per_gpu_h=e['deficit_usd']/target,thermal_sun=thermal(p,0),thermal_eclipse=thermal(p,p['eclipse_fraction']))
    (P/'orbital_results.json').write_text(json.dumps(out,indent=2)+'\n')
    for name,records in [('three_way_cost_carbon',rows),('orbital_latency',latency),('orbital_training',training)]:
        with (P/(name+'.csv')).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
    return out
if __name__=='__main__':run()
