"""Registered seed-block analysis of preserved exact Gaussian moments."""
from pathlib import Path
import json
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/first'
assert json.loads((OUT/'complete.json').read_text())['complete']
x=np.load(OUT/'moments.npz')['exact'];cohort=json.loads((OUT/'cohort.json').read_text())
worst=x.max(axis=(-2,-1));mean=x.mean(axis=(-2,-1))
def compare(a,b):
    delta=(a-b)/a
    return {'matrices':len(delta),'mean_relative_reduction':float(delta.mean()),'gain':int((delta>1e-10).sum()),'loss':int((delta< -1e-10).sum()),'tie':int((np.abs(delta)<=1e-10).sum())}
primary=compare(worst[:,2,0,0],worst[:,2,0,2]);block=((worst[:,2,0,0]-worst[:,2,0,2])/worst[:,2,0,0]).reshape(32,6).mean(axis=1)
rng=np.random.default_rng(20261217);bootstrap=block[rng.integers(0,32,(10000,32))].mean(axis=1);primary['seed_block_bootstrap_95']=np.quantile(bootstrap,[.025,.975]).tolist()
primary['by_family']={cohort[f]['family']:compare(worst[f::6,2,0,0],worst[f::6,2,0,2]) for f in range(6)}
secondary=[]
for b,budget in enumerate([32,128,512,2048]):
    for h,rho in enumerate([0,.5]):
        item={'budget':budget,'rho':rho}
        for j,name in [(1,'mean_sensitivity'),(2,'channel_envelope')]:
            item[name]={'worst':compare(worst[:,b,h,0],worst[:,b,h,j]),'mean':compare(mean[:,b,h,0],mean[:,b,h,j])}
        secondary.append(item)
result={'scope':'Authored fixed-coefficient Gaussian phase-noise diagnostic; no trained optical geometry or measured energy savings.','primary_channel_envelope_vs_uniform':primary,'strong_control_channel_envelope_vs_mean_sensitivity':compare(worst[:,2,0,1],worst[:,2,0,2]),'secondary':secondary}
target=ROOT/'results/analysis-first.json'
with target.open('x') as handle:json.dump(result,handle,indent=2);handle.write('\n')
print(json.dumps(result,indent=2))
