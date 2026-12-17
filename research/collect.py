"""First frozen authored coefficient/noise cohort. No training or optical bench claims."""
from pathlib import Path
import hashlib,json,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/first'
if OUT.exists():raise SystemExit('First output already exists; preserve it.')
OUT.mkdir(parents=True)
started=time.monotonic()
families=['flat','spectral_decay','shared_anchor','separate_anchors','cancellation','lognormal']
seeds=np.arange(7071,7103);freq=np.arange(-4,5);arguments=np.linspace(-.5,.5,65);features=np.exp(2j*np.pi*arguments[:,None]*freq)
budgets=np.array([32,128,512,2048]);rhos=np.array([0.,.5]);floor=.25/9
matrices=[];allocations=[];metadata=[]
def allocate(weight):
    root=np.sqrt(weight);lo=0.;hi=1./root.max()
    for _ in range(100):
        mid=(lo+hi)/2
        if np.maximum(floor,mid*root).sum()>1:hi=mid
        else:lo=mid
    beta=np.maximum(floor,(lo+hi)/2*root)
    assert abs(beta.sum()-1)<1e-12 and beta.min()>=floor
    return beta
for seed in seeds:
    for family_index,family in enumerate(families):
        rng=np.random.default_rng(np.random.SeedSequence([int(seed),family_index]))
        if family=='cancellation':phase=np.pi*(np.arange(9)%2)[None,:]+rng.uniform(-.1,.1,(8,9))
        else:phase=rng.uniform(-np.pi,np.pi,(8,9))
        amp=np.ones((8,9))
        if family in ['spectral_decay','cancellation']:amp*=np.power(1+np.abs(freq),-1.5)
        elif family=='shared_anchor':amp[:,4]*=8
        elif family=='separate_anchors':amp[np.arange(8),np.arange(8)%9]*=8
        elif family=='lognormal':amp=np.exp(rng.normal(0,1,(8,9)))
        F=amp*np.exp(1j*phase);F*=.8/np.linalg.norm(F,2)
        A=np.abs(F)**2;A/=A.sum(axis=1,keepdims=True)
        beta=np.stack([np.ones(9)/9,allocate(A.mean(axis=0)),allocate(A.max(axis=0))])
        matrices.append(F);allocations.append(beta);metadata.append({'seed':int(seed),'family':family})
matrices=np.asarray(matrices);allocations=np.asarray(allocations)
np.savez_compressed(OUT/'inputs.npz',matrices=matrices,allocations=allocations,arguments=arguments,frequencies=freq,budgets=budgets,rhos=rhos)
(OUT/'cohort.json').write_text(json.dumps(metadata,indent=2)+'\n')
exact=np.empty((192,4,2,3,8,65));linear=np.empty((192,4,3,8))
for i,(F,policies) in enumerate(zip(matrices,allocations)):
    energy=(np.abs(F)**2).sum(axis=1);z=F[:,None,:]*features[None,:,:]
    for b,N in enumerate(budgets):
        for j,beta in enumerate(policies):
            variance=1/(N*beta);linear[i,b,j]=(np.abs(F)**2/ beta).sum(axis=1)/N/energy
            for h,rho in enumerate(rhos):
                covariance=rho*np.sqrt(variance[:,None]*variance[None,:]);np.fill_diagonal(covariance,variance)
                assert np.linalg.eigvalsh(covariance).min()>0
                kernel=np.exp(-.5*(variance[:,None]+variance[None,:]-2*covariance))-np.exp(-variance[:,None]/2)-np.exp(-variance[None,:]/2)+1
                values=np.einsum('kap,pq,kaq->ka',z,kernel,z.conj()).real
                assert np.isfinite(values).all() and values.min()>-1e-12
                if rho==0:
                    other=(np.abs(z)**2*(1-np.exp(-variance))).sum(axis=-1)+np.abs((z*(np.exp(-variance/2)-1)).sum(axis=-1))**2
                    assert np.allclose(values,other,rtol=1e-10,atol=1e-12)
                exact[i,b,h,j]=np.maximum(0,values)/energy[:,None]
    if (i+1)%24==0:print(f'Saved computation {i+1}/192',flush=True)
np.savez_compressed(OUT/'moments.npz',exact=exact,linear=linear)
# Prospective Monte Carlo sanity check; shared standard draws across policies.
checks=[];rng=np.random.default_rng(120170);trials=32768
for family_index,family in enumerate(families):
    i=family_index;F=matrices[i];energy=(np.abs(F)**2).sum(axis=1)
    for b in [0,2]:
        for h,rho in enumerate(rhos):
            common=rng.standard_normal((trials,1));independent=rng.standard_normal((trials,9));standard=np.sqrt(rho)*common+np.sqrt(1-rho)*independent
            for j,beta in enumerate(allocations[i]):
                phase=standard/np.sqrt(budgets[b]*beta);perturbation=np.exp(1j*phase)-1
                for a in [0,32,64]:
                    z=F*features[a];error=np.abs(perturbation@z.T)**2/energy
                    means=error.mean(axis=0);se=error.std(axis=0,ddof=1)/np.sqrt(trials);truth=exact[i,b,h,j,:,a]
                    checks.append({'matrix':i,'family':family,'budget_index':b,'rho_index':h,'policy_index':j,'argument_index':a,'trials':trials,'mean':means.tolist(),'standard_error':se.tolist(),'exact':truth.tolist(),'within_six_se':bool(np.all(np.abs(means-truth)<=6*se+1e-10))})
(OUT/'monte-carlo.json').write_text(json.dumps(checks,indent=2)+'\n')
assert all(c['within_six_se'] for c in checks),'MC check failed; preserve first evidence and investigate.'
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(OUT/'complete.json').write_text(json.dumps({'complete':True,'matrices':192,'conditions':4608,'channel_argument_moments':int(exact.size),'monte_carlo_checks':len(checks),'monte_carlo_channel_checks':len(checks)*8,'elapsed_seconds':time.monotonic()-started},indent=2)+'\n')
print('First collection complete.',flush=True)
