"""Create hash-bound on-demand case projections from the independently checked first run."""
from pathlib import Path
import hashlib,json
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'site/data'
assert json.loads((ROOT/'results/independent-first.json').read_text())['passed']
inputs=np.load(ROOT/'results/first/inputs.npz');exact=np.load(ROOT/'results/first/moments.npz')['exact'];cohort=json.loads((ROOT/'results/first/cohort.json').read_text());analysis=json.loads((ROOT/'results/analysis-first.json').read_text())
OUT.mkdir(parents=True,exist_ok=True);(OUT/'cases').mkdir(exist_ok=True)
manifest={};catalog=[]
def save(name,value):
    target=OUT/name;target.write_text(json.dumps(value,separators=(',',':'),allow_nan=False)+'\n');manifest[name]=hashlib.sha256(target.read_bytes()).hexdigest()
for i,row in enumerate(cohort):
    key=f"{row['family']}-{row['seed']}";F=inputs['matrices'][i];energy=np.sum(abs(F)**2,axis=1);case=exact[i]
    record={'id':key,'index':i,**row,'matrix_real':F.real.tolist(),'matrix_imag':F.imag.tolist(),'coefficient_energy':(abs(F)**2/energy[:,None]).tolist(),'allocations':inputs['allocations'][i].tolist(),'exact_normalized_mse':case.tolist(),'worst':case.max(axis=(-2,-1)).tolist(),'mean':case.mean(axis=(-2,-1)).tolist()}
    save('cases/'+key+'.json',record)
    catalog.append({k:record[k] for k in ['id','index','seed','family','worst','mean']})
save('catalog.json',{'title':'Photon Ledger','source':'Rahman, Shen and Ozcan, arXiv2608.04582v1, Eq16','source_url':'https://arxiv.org/abs/2608.04582v1','budgets':inputs['budgets'].tolist(),'rhos':inputs['rhos'].tolist(),'arguments':inputs['arguments'].tolist(),'frequencies':inputs['frequencies'].tolist(),'policies':['Uniform','Mean sensitivity','Channel envelope'],'default':'lognormal-7071','default_selection':'First seed of the authored lognormal family, shown to make failures inspectable. Not a representative or best-performing example.','analysis':analysis,'cohort':catalog,'scope':'Authored fixed calibrated coefficients and Gaussian encoder phase model; no trained optical geometry, physical photon-allocation realization or measured system-energy saving.'})
(OUT/'hashes.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Projected192matrices/4608conditions with193hash-bound on-demand JSON bodies.')
