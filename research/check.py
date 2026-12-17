"""Independent real/imaginary trigonometric verification; no collector imports."""
from pathlib import Path
import hashlib,json
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/first'
manifest=json.loads((OUT/'manifest.json').read_text())
for name,expected in manifest.items():assert hashlib.sha256((OUT/name).read_bytes()).hexdigest()==expected,name
inputs=np.load(OUT/'inputs.npz');moments=np.load(OUT/'moments.npz');F=inputs['matrices'];beta=inputs['allocations'];arguments=inputs['arguments'];frequency=inputs['frequencies'];cohort=json.loads((OUT/'cohort.json').read_text())
assert F.shape==(192,8,9) and beta.shape==(192,3,9)
assert np.array_equal(frequency,np.arange(-4,5)) and np.array_equal(arguments,np.linspace(-.5,.5,65))
assert np.array_equal(inputs['budgets'],[32,128,512,2048]) and np.array_equal(inputs['rhos'],[0,.5])
assert moments['exact'].shape==(192,4,2,3,8,65)
families=['flat','spectral_decay','shared_anchor','separate_anchors','cancellation','lognormal']
maximum=0.
for m,entry in enumerate(cohort):
    seed=7071+m//6;family_index=m%6;family=families[family_index]
    assert entry=={'seed':seed,'family':family}
    rng=np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed,family_index])))
    phase=(np.pi*(np.arange(9)%2)[None,:]+rng.uniform(-.1,.1,(8,9))) if family=='cancellation' else rng.uniform(-np.pi,np.pi,(8,9))
    amplitude=np.ones((8,9))
    if family in ('spectral_decay','cancellation'):amplitude*=1/(1+abs(frequency))**1.5
    if family=='shared_anchor':amplitude[:,4]=8
    if family=='separate_anchors':
        for k in range(8):amplitude[k,k]=8
    if family=='lognormal':amplitude=np.exp(rng.normal(0,1,(8,9)))
    expected=amplitude*(np.cos(phase)+1j*np.sin(phase));expected*=.8/np.linalg.svd(expected,compute_uv=False)[0]
    assert np.allclose(expected,F[m],rtol=1e-13,atol=1e-14)
    assert abs(np.linalg.svd(F[m],compute_uv=False)[0]-.8)<1e-12
    energy=np.sum(F[m].real**2+F[m].imag**2,axis=1)
    sensitivity=(F[m].real**2+F[m].imag**2)/energy[:,None]
    assert np.allclose(beta[m].sum(axis=1),1,atol=1e-13) and beta[m].min()>=.25/9-1e-14
    assert np.allclose(beta[m,0],np.ones(9)/9,atol=1e-14)
    # KKT check of each floored weighted sum optimum, not the collector's bisection.
    for j,weight in [(1,sensitivity.mean(axis=0)),(2,sensitivity.max(axis=0))]:
        free=beta[m,j]>.25/9+1e-12;gradient=weight/beta[m,j]**2
        multiplier=gradient[free].mean();assert np.allclose(gradient[free],multiplier,rtol=1e-10)
        assert np.all(gradient[~free]<=multiplier+1e-10)
    angle=2*np.pi*arguments[:,None]*frequency[None,:]
    features=np.cos(angle)+1j*np.sin(angle);z=F[m,:,None,:]*features[None,:,:]
    real=z.real;imag=z.imag
    for b,N in enumerate(inputs['budgets']):
        for j in range(3):
            variance=1/(N*beta[m,j]);linear=np.sum(sensitivity/beta[m,j],axis=1)/N
            assert np.allclose(linear,moments['linear'][m,b,j],rtol=1e-12,atol=1e-13)
            for h,rho in enumerate(inputs['rhos']):
                cross=rho*np.outer(np.sqrt(variance),np.sqrt(variance));np.fill_diagonal(cross,variance)
                difference=np.exp(-.5*(variance[:,None]+variance[None,:]-2*cross));summation=np.exp(-.5*(variance[:,None]+variance[None,:]+2*cross))
                cosine=.5*(difference+summation)-np.exp(-variance[:,None]/2)-np.exp(-variance[None,:]/2)+1
                sine=.5*(difference-summation)
                e_real=np.einsum('kap,pq,kaq->ka',real,cosine,real)+np.einsum('kap,pq,kaq->ka',imag,sine,imag)
                e_imag=np.einsum('kap,pq,kaq->ka',imag,cosine,imag)+np.einsum('kap,pq,kaq->ka',real,sine,real)
                calculated=(e_real+e_imag)/energy[:,None];saved=moments['exact'][m,b,h,j]
                maximum=max(maximum,float(np.max(abs(calculated-saved))))
                assert np.allclose(calculated,saved,rtol=1e-10,atol=1e-12),(m,b,h,j)
                assert calculated.min()>-1e-12
checks=json.loads((OUT/'monte-carlo.json').read_text());assert len(checks)==216
for item in checks:
    exact=moments['exact'][item['matrix'],item['budget_index'],item['rho_index'],item['policy_index'],:,item['argument_index']]
    assert np.allclose(item['exact'],exact,rtol=1e-13,atol=1e-13)
    assert np.all(np.abs(np.array(item['mean'])-exact)<=6*np.array(item['standard_error'])+1e-10)
receipt={'passed':True,'matrices':192,'conditions':4608,'verified_channel_argument_moments':int(moments['exact'].size),'maximum_absolute_moment_difference':maximum,'allocation_kkt_and_common_floor_checked':True,'cohort_reconstructed':True,'monte_carlo_channel_checks':len(checks)*8,'method':'Independent real/imaginary Gaussian cosine/sine moments, separate seeded input reconstruction and weighted-allocation KKT checks; no collector imports.'}
with (ROOT/'results/independent-first.json').open('x') as handle:json.dump(receipt,handle,indent=2);handle.write('\n')
print(json.dumps(receipt,indent=2))
