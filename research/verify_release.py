"""Verify first scientific bodies and every projected case against saved arrays."""
from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
seals=json.loads((ROOT/'science-seals.json').read_text())
for name,expected in seals.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name
assert json.loads((ROOT/'results/independent-first.json').read_text())['passed']
assert json.loads((ROOT/'results/analysis-independent-first.json').read_text())['passed']
inputs=np.load(ROOT/'results/first/inputs.npz');x=np.load(ROOT/'results/first/moments.npz')['exact'];catalog=json.loads((ROOT/'site/data/catalog.json').read_text());hashes=json.loads((ROOT/'site/data/hashes.json').read_text())
assert len(catalog['cohort'])==192 and len(hashes)==193
assert catalog['analysis']==json.loads((ROOT/'results/analysis-first.json').read_text())
for name,expected in hashes.items():assert hashlib.sha256((ROOT/'site/data'/name).read_bytes()).hexdigest()==expected
for i,row in enumerate(catalog['cohort']):
    d=json.loads((ROOT/'site/data/cases'/f"{row['id']}.json").read_text());assert d['index']==i
    assert np.array_equal(d['exact_normalized_mse'],x[i])
    assert np.array_equal(d['allocations'],inputs['allocations'][i])
    assert np.array_equal(np.asarray(d['matrix_real'])+1j*np.asarray(d['matrix_imag']),inputs['matrices'][i])
    assert np.array_equal(d['worst'],x[i].max(axis=(-2,-1))) and np.array_equal(d['mean'],x[i].mean(axis=(-2,-1)))
    assert row['worst']==d['worst'] and row['mean']==d['mean']
print(f'Preserved {len(seals)} science bodies; all192 projected matrices and2396160moments match.')
