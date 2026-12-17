"""Rebuild the registered aggregate and seed-block interval without analyzer imports."""
from pathlib import Path
import json,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
assert json.loads((ROOT/'results/independent-first.json').read_text())['passed']
x=np.load(ROOT/'results/first/moments.npz')['exact'];result=json.loads((ROOT/'results/analysis-first.json').read_text())
primary=[];strong=[]
for i in range(192):
    uniform=float(np.max(x[i,2,0,0]));mean=float(np.max(x[i,2,0,1]));candidate=float(np.max(x[i,2,0,2]));primary.append((uniform-candidate)/uniform);strong.append((mean-candidate)/mean)
def check(values,saved):
    assert saved['matrices']==len(values)
    assert math.isclose(math.fsum(values)/len(values),saved['mean_relative_reduction'],rel_tol=1e-12,abs_tol=1e-14)
    assert sum(v>1e-10 for v in values)==saved['gain']
    assert sum(v< -1e-10 for v in values)==saved['loss']
    assert sum(abs(v)<=1e-10 for v in values)==saved['tie']
check(primary,result['primary_channel_envelope_vs_uniform']);check(strong,result['strong_control_channel_envelope_vs_mean_sensitivity'])
for f,name in enumerate(['flat','spectral_decay','shared_anchor','separate_anchors','cancellation','lognormal']):check(primary[f::6],result['primary_channel_envelope_vs_uniform']['by_family'][name])
blocks=np.array([math.fsum(primary[i:i+6])/6 for i in range(0,192,6)]);rng=np.random.Generator(np.random.PCG64(20261217));indices=rng.integers(0,32,(10000,32));interval=np.quantile(blocks[indices].mean(axis=1),[.025,.975]);assert np.allclose(interval,result['primary_channel_envelope_vs_uniform']['seed_block_bootstrap_95'],rtol=1e-12,atol=1e-14)
for item in result['secondary']:
    b=[32,128,512,2048].index(item['budget']);h=[0,.5].index(item['rho'])
    for j,policy in [(1,'mean_sensitivity'),(2,'channel_envelope')]:
        for objective in ['worst','mean']:
            operation=np.max if objective=='worst' else np.mean
            changes=[]
            for i in range(192):
                baseline=float(operation(x[i,b,h,0]));candidate=float(operation(x[i,b,h,j]));changes.append((baseline-candidate)/baseline)
            check(changes,item[policy][objective])
receipt={'passed':True,'primary_matrices':192,'seed_blocks':32,'bootstrap_draws':10000,'secondary_conditions':8,'all_registered_counts_means_and_interval_checked':True}
with (ROOT/'results/analysis-independent-first.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt))
