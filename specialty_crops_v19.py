"""Illustrative site-level enterprise budgets; not forecasts, no new carbon credit.
No external dependencies. All prices are realized producer prices, not shelf prices.
"""
import csv,json
from pathlib import Path
P=Path(__file__).resolve().parent
# Inputs, not observed DGA yields. Fixed annual cost includes indicative facility capital recovery,
# staffing overhead, heat exchanger, electricity, land/rent, and distribution overhead; variable includes crop labour/input.
CROPS=[
 dict(name='Lion’s mane / shiitake',area_m2=1000,fresh_kg_m2=20,dry_share=.25,recovery=.10,fresh_price=18,dry_price=110,grow_cost_kg=8,dry_pack_cost_kg=20,fixed_usd=70000,heat_kwh_m2=150,temperature='50–60°C',site='separate controlled mushroom rooms'),
 dict(name='Specialty hot peppers',area_m2=1000,fresh_kg_m2=8,dry_share=.30,recovery=.18,fresh_price=5,dry_price=28,grow_cost_kg=2.5,dry_pack_cost_kg=5,fixed_usd=18000,heat_kwh_m2=250,temperature='50–60°C',site='sunlit greenhouse'),
 dict(name='Lemon verbena',area_m2=1000,fresh_kg_m2=2,dry_share=1,recovery=.20,fresh_price=0,dry_price=45,grow_cost_kg=3,dry_pack_cost_kg=8,fixed_usd=12000,heat_kwh_m2=180,temperature='35–45°C',site='lightly heated greenhouse'),
 dict(name='Chamomile',area_m2=1000,fresh_kg_m2=.60,dry_share=1,recovery=.20,fresh_price=0,dry_price=40,grow_cost_kg=3,dry_pack_cost_kg=8,fixed_usd=3000,heat_kwh_m2=0,temperature='35–45°C',site='outdoor / unheated tunnel'),
 dict(name='Lavender',area_m2=1000,fresh_kg_m2=.40,dry_share=1,recovery=.25,fresh_price=0,dry_price=35,grow_cost_kg=3,dry_pack_cost_kg=8,fixed_usd=2500,heat_kwh_m2=0,temperature='30–40°C',site='outdoor / unheated tunnel'),
]
SITES=18; HEAT_PER_KG_WATER=1.5; SAFFRON_AREA=1000; SAFFRON_YIELD=.5; SAFFRON_PRICE=12; FLOWERS_G=160; MINUTES_1000=170; WAGE=25; SAFFRON_FIXED=2000; HIVES=20; HONEY_LB=31; HONEY_PRICE=5.5; HIVE_COST=150; HABITAT_COST=500; HABITAT_M2=5000

def calc(y=1,p=1,c=1):
 rows=[]
 for x in CROPS:
  a=x['area_m2']; fresh=a*x['fresh_kg_m2']*y; dryfeed=fresh*x['dry_share']; dry=dryfeed*x['recovery']; freshsold=fresh-dryfeed; revenue=p*(freshsold*x['fresh_price']+dry*x['dry_price']); cost=c*(fresh*x['grow_cost_kg']+dry*x['dry_pack_cost_kg']+x['fixed_usd']); rows.append(dict(product=x['name'],site=x['site'],area_m2=a,colonies=0,fresh_sold_kg=freshsold,dried_sold_kg=dry,honey_lb=0,revenue_usd=revenue,cost_usd=cost,net_usd=revenue-cost,dryer_heat_kwh=(dryfeed-dry)*HEAT_PER_KG_WATER,growing_heat_kwh=a*x['heat_kwh_m2'],break_even_dry_usd_kg=(cost-p*freshsold*x['fresh_price'])/dry,temperature=x['temperature']))
 g=SAFFRON_AREA*SAFFRON_YIELD*y; labour=g*FLOWERS_G*MINUTES_1000/1000/60*WAGE; cost=c*(labour+SAFFRON_FIXED); rev=g*SAFFRON_PRICE*p
 rows.append(dict(product='Saffron',site='outdoor raised beds',area_m2=SAFFRON_AREA,colonies=0,fresh_sold_kg=0,dried_sold_kg=g/1000,honey_lb=0,revenue_usd=rev,cost_usd=cost,net_usd=rev-cost,dryer_heat_kwh=g/1000*4*HEAT_PER_KG_WATER,growing_heat_kwh=0,break_even_dry_usd_kg=cost/(g/1000),temperature='40–50°C'))
 lb=HIVES*HONEY_LB*y; rev=lb*HONEY_PRICE*p; cost=c*(HIVES*HIVE_COST+HABITAT_COST); rows.append(dict(product='Low Carbon Honey (proposed)',site='apiary + diverse forage, not saffron monoculture',area_m2=HABITAT_M2,colonies=HIVES,fresh_sold_kg=0,dried_sold_kg=0,honey_lb=lb,revenue_usd=rev,cost_usd=cost,net_usd=rev-cost,dryer_heat_kwh=0,growing_heat_kwh=0,break_even_dry_usd_kg='',temperature='no crop dryer'))
 return rows

def run():
 rows=calc(); base=json.loads((P/'cost_v18.json').read_text())['rows'][0]; denom=base['annual_tokens']/1e12; heat=json.loads((P/'dga_results.json').read_text())['heat_network']; summary={}
 for name,y,p,c in [('low',.7,.8,1.15),('central',1,1,1),('high',1.25,1.2,.95)]:
  rr=calc(y,p,c); gross=sum(x['revenue_usd'] for x in rr)*SITES; cost=sum(x['cost_usd'] for x in rr)*SITES; net=gross-cost; summary[name]=dict(yield_multiplier=y,price_multiplier=p,cost_multiplier=c,annual_revenue_usd=gross,annual_cost_usd=cost,annual_net_usd=net,cost_per_trillion_if_incremental_usd=base['net_usd_per_trillion']-net/denom,net_offset_per_trillion_usd=net/denom,annual_dryer_heat_mwh=sum(x['dryer_heat_kwh'] for x in rr)*SITES/1000,annual_growing_heat_mwh=sum(x['growing_heat_kwh'] for x in rr)*SITES/1000)
 # Counterfactual: mushrooms destined for drying have fresh sale opportunity. Drying only beats fresh when recovered value exceeds foregone fresh proceeds + drying cost.
 m=CROPS[0]; threshold=m['fresh_price']/m['recovery']+m['dry_pack_cost_kg'];
 result=dict(sites=SITES,rows_per_site=rows,scenarios=summary,inputs=CROPS,annual_honey_lb=SITES*HIVES*HONEY_LB,wa_honey_share=SITES*HIVES*HONEY_LB/2046000,wa_2025_honey_lb=2046000,wa_2025_yield_lb=31,wa_2025_producer_price_usd_lb=4.36,honey_break_even_usd_lb=(HIVES*HIVE_COST+HABITAT_COST)/(HIVES*HONEY_LB),saffron_labor_hours_g=FLOWERS_G*MINUTES_1000/1000/60,mushroom_drying_parity_usd_kg=threshold,baseline_cost_usd_trillion=base['net_usd_per_trillion'],farm_dryer_heat_mwh=heat['delivered_twh']['farm drying (discounted)']*1e6,baseline_market_produce_usd=320e6,notes='Incremental pilot area and costs only; not added to base case, existing free and market produce intact. If substituting space, deduct displaced net margin and heat opportunity cost. No pollination-service, carbon or brand premium credit. Price, yield and cost are screening assumptions. Heat use is annual energy only, not a dispatch or seasonal capacity guarantee. Fresh and dry outputs mutually exclusive.')
 (P/'specialty_crops_v19.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
 for fn,data in [('specialty_crops_v19.csv',rows),('specialty_crop_sensitivity_v19.csv',[dict(scenario=k,**v) for k,v in summary.items()])]:
  with (P/fn).open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=data[0]);w.writeheader();w.writerows(data)
 return result
if __name__=='__main__': run()
