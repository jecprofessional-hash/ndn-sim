#!/usr/bin/env python3
"""Re-run the paper-scale experiment matrix against this ndnSIM checkout.

Build the two programs first, then pass the ns-3 build directory.
"""
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NS3 = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path('/home/pratick/ndnSIM/ns-3')
OUT = ROOT / 'analysis' / 'paper-wide'
RAW = OUT / 'raw'
RAW.mkdir(parents=True, exist_ok=True)

small = NS3 / 'build-opt/src/ndnSIM/examples/ns3.35-ndn-ndnadc-small-scale-optimized'
multi = NS3 / 'build-opt/src/ndnSIM/examples/ns3.35-ndn-ndnadc-multi-node-optimized'
env = os.environ.copy()
env['LD_LIBRARY_PATH'] = str(NS3 / 'build-opt/lib') + ':' + env.get('LD_LIBRARY_PATH', '')

# Exact Table VIII orthogonal array. Each row is repeated with three ns-3
# random streams to estimate seed sensitivity.
rows = [
(.05,1,.9),(.05,1.25,.925),(.05,1.5,.95),(.05,1.75,.975),
(.10,1,.925),(.10,1.25,.9),(.10,1.5,.975),(.10,1.75,.95),
(.15,1,.95),(.15,1.25,.975),(.15,1.5,.9),(.15,1.75,.925),
(.20,1,.975),(.20,1.25,.95),(.20,1.5,.925),(.20,1.75,.9)]

small_metrics = ['packets_c1','packets_c2','throughput_c1','throughput_c2','throughput_total',
                 'full_delay_c1','full_delay_c2','full_delay_avg','last_delay_c1','last_delay_c2',
                 'last_delay_avg','tx_mean_c1','tx_mean_c2','tx_mean_avg']
multi_metrics = ['total_throughput']

def number(pattern, out, default=''):
    m = re.search(pattern, out)
    return float(m.group(1)) if m else default

def run(exe, args, label):
    cmd = [str(exe), *args]
    p = subprocess.run(cmd, cwd=NS3, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (RAW / f'{label}.txt').write_text('$ ' + ' '.join(cmd) + '\n' + p.stdout)
    if p.returncode:
        raise RuntimeError(f'{label} exited {p.returncode}; see {RAW / (label + ".txt")}')
    return p.stdout

def parse_small(out):
    vals = {}
    for label, key in [('Data Packets Received','packets'),('Throughput (Mbps)','throughput'),
                       ('Full Delay Mean (s)','full_delay'),('Last Delay Mean (s)','last_delay'),
                       ('Transmission Count Mean','tx_mean')]:
        m = re.search(r'^'+re.escape(label)+r'\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)', out, re.M)
        if m:
            vals[key+'_c1'], vals[key+'_c2'], vals[key+'_total' if key=='throughput' else key+'_avg'] = map(float,m.groups())
    return vals

def parse_multi(out):
    return {'total_throughput': number(r'Total Average Throughput:\s*([\d.]+)', out)}

records=[]
def collect(topology, scheme, seed, args, exe, parser, extra=''):
    label = f'{topology}_{scheme.replace("/","_")}_{extra or "default"}_seed{seed}'
    out = run(exe, args + [f'--RngRun={seed}'], label)
    rec={'topology':topology,'scheme':scheme,'seed':seed,**parser(out)}
    records.append(rec)
    print(f'completed {label}', flush=True)

# Table VIII exact factor combinations, use three independent seeds per point.
for i,(g,m,d) in enumerate(rows,1):
    for seed in (1,2,3):
        collect('small-parameter',f'exp{i:02d}',seed,
                [f'--gamma={g}',f'--mSoft={m}',f'--dSoft={d}','--scheme=ndnADC'],small,parse_small,
                f'g{g}_m{m}_d{d}')

# Small-topology comparisons/ablations available in this checkout. AIMD is
# ndnSIM ConsumerWindow and PCON is stock ConsumerPcon, not paper-specific forks.
configs=[('ndnADC',['--scheme=ndnADC']),('ndnADC-nosoft',['--scheme=ndnADC-nosoft']),
         ('ndnADC-cwnd',['--scheme=ndnADC-cwnd']),('AIMD',['--scheme=AIMD']),('PCON',['--scheme=PCON'])]
configs += [(f'CBR{rate}',['--scheme=CBR',f'--cbrFrequency={rate}']) for rate in (200,500)]
for scheme,args in configs:
    for seed in (1,2,3):
        collect('small-comparison',scheme,seed,args,small,parse_small)

# 40-node comparison: three seeds for ndnADC and one seed for the primary
# CBR200 reference. Higher CBR rates were prohibitively slow in this checkout.
for scheme,args,seeds in [('ndnADC',['--scheme=ndnADC'],(1,2,3)),
                          ('CBR200',['--scheme=CBR','--cbrFrequency=200'],(1,))]:
    for seed in seeds:
        collect('multi-nakagami',scheme,seed,args,multi,parse_multi)
# Paper Fig. 13 robustness condition (Jakes) for the selected controller.
for seed in (1,2,3):
    collect('multi-jakes','ndnADC',seed,['--scheme=ndnADC','--fadingModel=jakes'],multi,parse_multi)

# Stable columns: one row per run, including missing metrics as blank cells.
fields=sorted({k for row in records for k in row})
with (OUT/'runs.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(records)
print(f'wrote {len(records)} runs to {OUT / "runs.csv"}', flush=True)
