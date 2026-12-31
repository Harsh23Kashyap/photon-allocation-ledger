const $=id=>document.getElementById(id),colors=['#5c5366','#a55d24','#713e62'],dash=['','7 4','2 4'];
const state={id:'lognormal-7071',budget:2,rho:0,channel:0,family:'all',search:'',opened:false};
let catalog,hashes,current,requestId=0,note='',undo=null,traceTimer=null,traceStep=0,observer;
try{note=localStorage.getItem('photon-ledger:note')||'';}catch{}
const nice=s=>s.replaceAll('_',' '),number=x=>Number(x).toPrecision(5),percent=x=>(100*x).toFixed(2)+'%',escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const table=(heads,rows)=>`<table><thead><tr>${heads.map(x=>`<th scope="col">${escape(x)}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map(x=>`<td>${escape(x)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
const svg=(body,label,height=360)=>`<svg viewBox="0 0 720 ${height}" role="img" aria-label="${escape(label)}" xmlns="http://www.w3.org/2000/svg"><g font-family="Source, sans-serif" font-size="16" fill="#332b39">${body}</g></svg>`;
async function checked(name){const response=await fetch('data/'+name,{cache:'no-store'});if(!response.ok)throw Error(`HTTP ${response.status} for ${name}`);const bytes=await response.arrayBuffer();const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');if(digest!==hashes[name])throw Error(`Evidence checksum differs for ${name}`);return JSON.parse(new TextDecoder().decode(bytes));}
function filtered(){return catalog.cohort.filter(c=>(state.family==='all'||c.family===state.family)&&String(c.seed).includes(state.search));}
function stopTrace(){if(traceTimer)clearInterval(traceTimer);traceTimer=null;document.querySelectorAll('#stages li').forEach(e=>e.classList.remove('active'));if($('play'))$('play').textContent='Trace one inference';}
function trace(){stopTrace();if(matchMedia('(prefers-reduced-motion: reduce)').matches){$('flow-status').textContent='Reduced motion: use the four static steps above.';return;}traceStep=0;const advance=()=>{document.querySelectorAll('#stages li').forEach((e,i)=>e.classList.toggle('active',i===traceStep));$('flow-status').textContent=`Step ${traceStep+1} of 4. This is an explanation, not a new measurement.`;traceStep++;if(traceStep>4){stopTrace();$('flow-status').textContent='Trace complete. No new experiment was run.';}};advance();$('play').textContent='Stop trace';traceTimer=setInterval(advance,900);}
function controls(){
  $('desk').hidden=!state.opened;$('note').value=note;$('undo-note').disabled=undo===null;
  $('families').innerHTML=['all',...new Set(catalog.cohort.map(c=>c.family))].map(f=>`<button data-family="${f}" aria-pressed="${f===state.family}">${f==='all'?'All families':nice(f)}</button>`).join('');
  $('search').value=state.search;const rows=filtered();$('case-count').textContent=`${rows.length} of 192 matrices. ${rows.length?'Choose a saved map.':'No match. Clear the seed search or choose another family.'}`;
  $('cases').innerHTML=rows.map(c=>`<button data-case="${c.id}" aria-pressed="${state.id===c.id}">${nice(c.family)} · ${c.seed}</button>`).join('');
  const pos=rows.findIndex(c=>c.id===state.id);$('previous-case').disabled=pos<=0;$('next-case').disabled=pos<0||pos>=rows.length-1;
  $('budgets').innerHTML=catalog.budgets.map((n,i)=>`<button data-budget="${i}" aria-pressed="${i===state.budget}">${n}</button>`).join('');
  $('noise').innerHTML=['Independent, ρ = 0','Correlated stress, ρ = 0.5'].map((n,i)=>`<button data-rho="${i}" aria-pressed="${i===state.rho}">${n}</button>`).join('');
  $('channels').innerHTML=Array.from({length:8},(_,i)=>`<button data-channel="${i}" aria-pressed="${i===state.channel}">Output ${i+1}</button>`).join('');
}
function legend(y){return catalog.policies.map((p,i)=>`<line x1="${16+i*230}" x2="${40+i*230}" y1="${y}" y2="${y}" stroke="${colors[i]}" stroke-width="3" stroke-dasharray="${dash[i]}"/><text x="${48+i*230}" y="${y+5}">${p}</text>`).join('');}
function plots(){
  const values=current.exact_normalized_mse[state.budget][state.rho],worst=values.map(policy=>policy.map(channel=>Math.max(...channel))),max=Math.max(...worst.flat())*1.08;
  let body=legend(20);
  for(let k=0;k<8;k++){const y=62+k*38;body+=`<text x="16" y="${y+5}">Output ${k+1}</text><line x1="140" x2="680" y1="${y}" y2="${y}" stroke="#c6bac6"/>`;for(let p=0;p<3;p++)body+=`<circle cx="${140+540*worst[p][k]/max}" cy="${y}" r="${p===2?6:4}" fill="${colors[p]}" stroke="#fffaf5" stroke-width="1"/>`;}
  body+=`<text x="140" y="382">0</text><text x="680" y="382" text-anchor="end">${number(max)}</text>`;$('channel-plot').innerHTML=svg(body,'Worst expected error over 65 input arguments, by output and allocation',404);
  $('channel-table').innerHTML=table(['Output',...catalog.policies],Array.from({length:8},(_,k)=>[k+1,...worst.map(p=>number(p[k]))]));
  const lines=values.map(p=>p[state.channel]);const ymax=Math.max(...lines.flat())*1.08;
  body=legend(20)+`<line x1="80" x2="680" y1="300" y2="300" stroke="#988b96"/><line x1="80" x2="80" y1="60" y2="300" stroke="#988b96"/><text x="12" y="66">${number(ymax)}</text><text x="55" y="302">0</text><text x="80" y="330">−0.5</text><text x="680" y="330" text-anchor="end">+0.5</text><text x="325" y="355">Input argument a</text>`;
  lines.forEach((line,p)=>body+=`<polyline points="${line.map((v,i)=>`${80+600*i/64},${300-240*v/ymax}`).join(' ')}" fill="none" stroke="${colors[p]}" stroke-width="2.5" stroke-dasharray="${dash[p]}"/>`);$('curve').innerHTML=svg(body,`Output ${state.channel+1} expected error across the saved argument grid`,376);$('curve-title').textContent=`Output ${state.channel+1}: error across the argument`;
  const allocations=current.allocations;body=legend(20);const highest=Math.max(...allocations.flat());
  for(let f=0;f<9;f++){const x=65+f*71;body+=`<text x="${x+15}" y="300" text-anchor="middle">${catalog.frequencies[f]}</text>`;for(let p=0;p<3;p++){const height=210*allocations[p][f]/highest;body+=`<rect x="${x+p*13}" y="${270-height}" width="10" height="${height}" fill="${colors[p]}"/>`;}}
  body+='<text x="245" y="332">Computational Fourier feature</text>';$('allocation-plot').innerHTML=svg(body,'Matched-total encoder fractions for all three policies',350);
  $('allocation-table').innerHTML=table(['Feature',...catalog.policies],catalog.frequencies.map((f,i)=>[f,...allocations.map(p=>number(p[i]))]));
  $('matrix-table').innerHTML=table(['Output / normalized energy',...catalog.frequencies],current.coefficient_energy.map((row,k)=>['Output '+(k+1),...row.map(x=>number(x))]));
}
function render(){if(!catalog)return;stopTrace();controls();$('case-detail').hidden=!current;$('export').disabled=!current;if(!current)return;
  $('identity').textContent=`Saved matrix ${current.index+1} of 192`;$('case-title').textContent=`${nice(current.family)} · seed ${current.seed}`;
  $('condition-copy').textContent=`Budget ${catalog.budgets[state.budget]}; ${state.rho?'authored correlated stress outside Eq. (16)’s independence assumption':'independent Gaussian encoder phase errors'}. All allocations sum to one and have the same minimum fraction.`;
  const worst=current.worst[state.budget][state.rho],reduction=(worst[0]-worst[2])/worst[0];
  $('verdict').textContent=Math.abs(reduction)<1e-10?'The envelope and uniform policies tie on this saved condition.':reduction>0?`Envelope allocation lowers the worst-grid error by ${percent(reduction)} versus uniform here.`:`Envelope allocation raises the worst-grid error by ${percent(-reduction)} versus uniform here. This case loses.`;
  $('metrics').innerHTML=catalog.policies.map((p,i)=>`<div class="metric"><span>${p}</span><strong>${number(worst[i])}</strong><span class="fine">Worst normalized expected MSE</span></div>`).join('');plots();
  const url=new URL(location.href);url.search=new URLSearchParams({case:state.id,N:catalog.budgets[state.budget],rho:catalog.rhos[state.rho],channel:state.channel+1}).toString();if(state.opened)url.hash='desk';history.replaceState(null,'',url);
}
async function choose(id, retrying = false) {
  const row = catalog.cohort.find(c => c.id === id);
  if (!row) return;
  const retry = $('retry-case');
  if (retrying && retry.getAttribute('aria-disabled') === 'true') return;
  if (retrying) retry.setAttribute('aria-disabled', 'true');
  const ticket = ++requestId;
  state.id = id;
  current = null;
  render();
  if (!retrying) $('case-error').hidden = true;
  try {
    const data = await checked('cases/' + id + '.json');
    if (ticket !== requestId) return;
    if (data.id !== id || data.exact_normalized_mse.length !== 4) throw Error('Case shape differs');
    current = data;
    render();
    if (document.activeElement === retry) {
      const title = $('case-title');
      title.tabIndex = -1;
      title.focus();
    }
    $('case-error').hidden = true;
  } catch (error) {
    if (ticket !== requestId) return;
    $('case-error').hidden = false;
    $('case-error-copy').textContent = error.message + '; no selected scientific result is available.';
  } finally {
    if (retrying) retry.removeAttribute('aria-disabled');
  }
}
function fullAudit(){const a=catalog.analysis.primary_channel_envelope_vs_uniform;$('strong-result').textContent='Against the stronger mean-sensitivity control, the average advantage is only 0.026%. The failures are part of the result.';$('opening-result').innerHTML=`<strong>${percent(a.mean_relative_reduction)}</strong><p>average reduction in the registered worst-channel metric versus uniform allocation.</p><p class="losses"><b>${a.gain} gains · ${a.loss} losses · ${a.tie} ties</b><br>192 authored matrices, budget 512, independent phase noise.</p>`;
  $('audit-content').innerHTML=table(['Family','Mean relative reduction','Gain','Loss','Tie'],Object.entries(a.by_family).map(([name,v])=>[nice(name),percent(v.mean_relative_reduction),v.gain,v.loss,v.tie]))+`<p>Registered primary mean: ${percent(a.mean_relative_reduction)}; seed-block 95% interval [${percent(a.seed_block_bootstrap_95[0])}, ${percent(a.seed_block_bootstrap_95[1])}]. All 4,608 conditions and 2,396,160 moments passed separate real/imaginary verification. All 1,728 registered Monte Carlo channel checks met their prospective tolerance.</p>`;
}
function resumeAfterRetry(retry) {
  if (document.activeElement !== retry) return;
  const title = document.querySelector('h1');
  title.tabIndex = -1;
  title.focus();
}
async function load(retrying = false) {
 const retry = $('retry');
 if (retry.getAttribute('aria-disabled') === 'true') return;
 if (retrying) retry.setAttribute('aria-disabled', 'true');
 current=null;$('open').disabled=true;if(!retrying)$('load-error').hidden=true;$('desk').hidden=true;try{const r=await fetch('data/hashes.json',{cache:'no-store'});if(!r.ok)throw Error(`HTTP ${r.status} for evidence hashes`);hashes=await r.json();catalog=await checked('catalog.json');if(catalog.cohort.length!==192)throw Error('Cohort is incomplete');const query=new URLSearchParams(location.search);state.id=catalog.cohort.some(c=>c.id===query.get('case'))?query.get('case'):catalog.default;const b=catalog.budgets.indexOf(Number(query.get('N'))),h=catalog.rhos.indexOf(Number(query.get('rho')));if(b>=0)state.budget=b;if(h>=0)state.rho=h;const channel=Number(query.get('channel'));if(channel>=1&&channel<=8)state.channel=channel-1;state.opened=location.hash==='#desk';fullAudit();$('open').disabled=false;await choose(state.id);resumeAfterRetry(retry);$('load-error').hidden=true;}catch(error){catalog=null;current=null;$('load-error').hidden=false;$('load-error-copy').textContent=error.message;$('opening-result').textContent='No checked finding is available.';$('strong-result').textContent='';$('export').disabled=true;}finally{retry.removeAttribute('aria-disabled');}}
function navigate(direction){const rows=filtered(),i=rows.findIndex(c=>c.id===state.id);if(rows[i+direction])choose(rows[i+direction].id);}
function exportCase(){if(!current)return;const payload={source:catalog.source,scope:catalog.scope,case_sha256:hashes['cases/'+state.id+'.json'],selection:{case:state.id,budget:catalog.budgets[state.budget],rho:catalog.rhos[state.rho],channel:state.channel+1},coefficient_map:current.matrix_real.map((r,k)=>r.map((v,p)=>[v,current.matrix_imag[k][p]])),allocations:current.allocations,normalized_mse:current.exact_normalized_mse[state.budget][state.rho],note};const link=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)+'\n'],{type:'application/json'}));link.href=url;link.download=`photon-ledger-${state.id}.json`;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);$('note-status').textContent='Exported the selected assumptions, full curves, allocations, coefficients and your note.';}
document.addEventListener('click',event=>{const button=event.target.closest('button');if(!button)return;
 if(button.dataset.case){choose(button.dataset.case);return;}if(button.dataset.family){state.family=button.dataset.family;state.search='';const rows=filtered();if(rows.length)choose(rows[0].id);else{current=null;render();}return;}
 for(const key of ['budget','rho','channel'])if(button.dataset[key]!==undefined){state[key]=Number(button.dataset[key]);render();return;}
 const actions={open:()=>{state.opened=true;render();$('desk').focus();},reset:()=>{Object.assign(state,{budget:2,rho:0,channel:0,family:'all',search:''});choose(catalog.default);},'previous-case':()=>navigate(-1),'next-case':()=>navigate(1),retry:()=>load(true),'retry-case':()=>choose(state.id,true),play:()=>traceTimer?stopTrace():trace(),'save-note':()=>{try{localStorage.setItem('photon-ledger:note',note);$('note-status').textContent='Saved on this device.';}catch{$('note-status').textContent='Local saving failed. Export your current note instead.';}},'clear-note':()=>{undo=note;note='';$('note').value='';try{localStorage.removeItem('photon-ledger:note');}catch{}$('undo-note').disabled=false;$('note-status').textContent='Cleared. Undo is available.';},'undo-note':()=>{if(undo===null)return;note=undo;undo=null;$('note').value=note;$('undo-note').disabled=true;try{localStorage.setItem('photon-ledger:note',note);}catch{}$('note-status').textContent='Previous note restored.';},export:exportCase};actions[button.id]?.();});
document.addEventListener('input',event=>{if(event.target.id==='note')note=event.target.value;if(event.target.id==='search'){state.search=event.target.value;const rows=filtered();if(rows.length)choose(rows[0].id);else{requestId++;current=null;render();}}});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stopTrace();});matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',stopTrace);
function observe(){observer?.disconnect();observer=new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stopTrace();});observer.observe($('flow'));}
document.addEventListener('study:restore',()=>{stopTrace();if(catalog){fullAudit();render();}else{$('note').value=note;}observe();});observe();load();
