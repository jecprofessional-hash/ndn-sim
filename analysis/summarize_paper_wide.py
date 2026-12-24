#!/usr/bin/env python3
"""Parse the captured paper-wide simulator outputs into reproducible CSV tables."""
import csv, glob, os, re, statistics
from pathlib import Path
BASE=Path(__file__).resolve().parent/'paper-wide'; RAW=BASE/'raw'
records=[]
for path in sorted(RAW.glob('*.txt')):
    if path.name.endswith('.failed.txt'): continue
    text=path.read_text(errors='replace'); name=path.stem
    rec={'run':name}
    for label,key in [('Data Packets Received','packets'),('Throughput (Mbps)','throughput'),('Full Delay Mean (s)','full_delay'),('Last Delay Mean (s)','last_delay'),('Transmission Count Mean','tx_mean')]:
        m=re.search(r'^'+re.escape(label)+r'\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)',text,re.M)
        if m:
            a,b,total=map(float,m.groups()); rec[key+'_c1']=a; rec[key+'_c2']=b
            rec[key+'_total' if key in ('throughput','packets') else key+'_consumer_avg']=total
    m=re.search(r'Total Average Throughput:\s*([\d.]+)',text)
    if m: rec['aggregate_throughput_mbps']=float(m.group(1))
    if len(rec)>1: records.append(rec)
fields=sorted({k for r in records for k in r})
with (BASE/'runs.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n'); w.writeheader(); w.writerows(records)

def stat_rows(groups, metric_keys, out):
    cols=['group','n']
    for key in metric_keys: cols += [key+'_mean',key+'_sd']
    with (BASE/out).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n'); w.writeheader()
        for group,rs in groups:
            row={'group':group,'n':len(rs)}
            for key in metric_keys:
                vals=[r[key] for r in rs if key in r]
                if vals: row[key+'_mean']=statistics.mean(vals); row[key+'_sd']=statistics.stdev(vals) if len(vals)>1 else 0.0
            w.writerow(row)

small=[r for r in records if 'throughput_total' in r and r['run'].startswith('small-')]
# Exact 16-row OA, with three independent RngRun streams per row.
exp_groups=[]
for i in range(1,17):
    rs=[r for r in small if re.search(fr'exp{i:02d}_',r['run'])]
    exp_groups.append((f'exp{i:02d}',rs))
stat_rows(exp_groups,['throughput_total','full_delay_consumer_avg','last_delay_consumer_avg','tx_mean_consumer_avg'],'parameter-experiments.csv')
# Marginal factor averages across balanced OA rows and all three seeds.
factor_groups=[]
for kind,levels,pat in [('gamma',['0.05','0.10','0.15','0.20'],r'g([0-9.]+)_'),('Msoft',['1','1.25','1.5','1.75'],r'_m([0-9.]+)_'),('Dsoft',['0.9','0.925','0.95','0.975'],r'_d([0-9.]+)_')]:
    for level in levels:
        vals=[r for r in small if 'small-parameter' in r['run'] and (m:=re.search(pat,r['run'])) and float(m.group(1))==float(level)]
        factor_groups.append((f'{kind}={level}',vals))
stat_rows(factor_groups,['throughput_total','full_delay_consumer_avg','last_delay_consumer_avg','tx_mean_consumer_avg'],'parameter-factor-marginals.csv')
# Supported small-scale comparison schemes. Exclude failed and obsolete CBR payload trial.
comp=[]
for scheme in ['ndnADC','ndnADC-nosoft','ndnADC-cwnd','AIMD','PCON','CBR200','CBR500']:
    rs=[r for r in small if r['run'].startswith('small-comparison_'+scheme+'_default_')]
    comp.append((scheme,rs))
stat_rows(comp,['throughput_total','full_delay_consumer_avg','last_delay_consumer_avg','tx_mean_consumer_avg'],'small-comparisons.csv')
# Paper-scale runs available: 3 seeds ndnADC, one 40-node CBR200, and 3 seeds Jakes.
mult=[r for r in records if 'aggregate_throughput_mbps' in r]
mg=[]
for label,prefix in [('ndnADC Nakagami','multi-nakagami_ndnADC_default_seed'),
                     ('CBR 200 Nakagami','multi-nakagami_CBR200_default_seed'),
                     ('ndnADC Jakes','multi-jakes_ndnADC_default_seed')]:
    mg.append((label,[r for r in mult if r['run'].startswith(prefix)]))
stat_rows(mg,['aggregate_throughput_mbps'],'multi-node-comparisons.csv')
print(f'{len(records)} captured successful runs; summaries written under {BASE}')
