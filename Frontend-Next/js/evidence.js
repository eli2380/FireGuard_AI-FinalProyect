/* FIREGUARD AI · evidencia real: lee data/experiments.json y calcula coincidencias, confianza y vacíos. Sin backend. */
(function(){
const $=id=>document.getElementById(id),q=s=>document.querySelector(s),qa=s=>[...document.querySelectorAll(s)];
const H=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const cl=x=>Math.max(0,Math.min(1,x)),rg=r=>Array.isArray(r)?r:[r,r];
const away=(v,r,s)=>{r=rg(r);return v<r[0]?(r[0]-v)/s:v>r[1]?(v-r[1])/s:0};
const fmt=(r,u)=>r==null?null:(Array.isArray(r)&&r[0]!=r[1]?r[0]+'–'+r[1]:rg(r)[0])+' '+u;
let X=[];
/* ---- núcleo: puntuación de similitud (gravedad, O₂, presión) ---- */
const fuelOk=(e,f)=>{const s=(e.fuel+' '+e.fuel_type).toLowerCase(),t=f.toLowerCase();return s.includes(t)||(t=='algodón'&&/algod/.test(s))};
function match(c){
 const L=X.map(e=>{const gm=c.g!=null&&Math.abs(e.gravity_g-c.g)<=.05;let s=0,s0=0;
  if(gm){const k=[e.o2!=null&&c.o!=null?1-away(c.o,e.o2,8):null,e.pressure_atm!=null&&c.p!=null?1-away(c.p,e.pressure_atm,.4):null].filter(v=>v!==null).map(cl);
   s0=k.length?k.reduce((a,b)=>a+b)/k.length*(k.length==2?1:.5):0;s=c.fuel&&!fuelOk(e,c.fuel)?s0*.5:s0}
  const inside=gm&&(e.o2==null||c.o==null||away(c.o,e.o2,1)==0)&&(e.pressure_atm==null||c.p==null||away(c.p,e.pressure_atm,1)==0);
  return{e,s,s0,gm,inside}}).sort((a,b)=>b.s-a.s);
 const nearO=L.filter(x=>x.s>=.6),top=nearO.slice(0,3),n=nearO.length,nf=L.filter(x=>x.s0>=.6&&x.s<.6).length,atG=L.filter(x=>x.gm).length;
 const conf=n?Math.round(100*top.reduce((a,x)=>a+x.s,0)/top.length*Math.min(1,n/3)):null;
 const reason=n?`${n} experimento${n>1?'s':''} cercano${n>1?'s':''} · similitud media ${Math.round(100*top.reduce((a,x)=>a+x.s,0)/top.length)} % (confianza = similitud × min(1, n/3); regla sin validar)`
  :nf?`Hay experimentos en estas condiciones, pero ninguno usa ${c.fuel}`:atG?`Hay ${atG} experimentos a ${c.g} g, pero ninguno cubre esas condiciones`:`Ningún experimento del catálogo a ${c.g} g`;
 return{covered:n>0,near:nearO.map(x=>x.e),best:nearO[0],all:L,conf,label:conf==null?'Sin evidencia':conf<40?'Baja':conf<70?'Media':'Alta',reason}}
function stateFrom(m,c){const b=m.best;if(!b)return null;const e=b.e;let k=e.obs_state||null;
 if(e.obs_o2_limits&&c.o!=null)k=c.o<e.obs_o2_limits[0]?'out':c.o<e.obs_o2_limits[1]?'deb':'sust';
 return k?{k,kind:b.inside?'Observado':'Inferido por cercanía',name:e.name,src:(b.inside?'Observado en ':'Inferido por cercanía a ')+e.name}:null}
/* ---- mapa de vacíos O₂ × presión (0 g) ---- */
const OB=[[0,10],[10,20],[20,30],[30,40],[40,101]],PB=[[2,99],[1.2,2],[.8,1.2],[.5,.8],[0,.5]];
const ov=(r,b)=>{r=rg(r);return r[0]<b[1]&&(r[1]>b[0]||(r[0]==r[1]&&r[0]>=b[0]))};
function gapCells(){return PB.map(pb=>OB.map(ob=>X.filter(e=>e.gravity_g==0&&e.o2!=null&&e.pressure_atm!=null&&ov(e.o2,ob)&&ov(e.pressure_atm,pb))))}
function gapSvg(C){let s='';C.forEach((row,i)=>{s+=`<text x="74" y="${i*50+34}" fill="#cfd8e6" font-size="12" text-anchor="end">${['>2','1.2–2','0.8–1.2','0.5–0.8','<0.5'][i]} atm</text>`;
 row.forEach((c,j)=>s+=`<rect x="${80+j*76}" y="${i*50+8}" width="72" height="46" rx="5" stroke="#1b2440" stroke-width="${c.length&&c.every(e=>rg(e.o2)[1]-rg(e.o2)[0]>10)?2:0}" stroke-dasharray="5 3" fill="${c.length?`rgba(255,118,46,${Math.min(.95,.35+c.length*.2)})`:'url(#hp)'}"><title>${c.length?c.map(e=>e.name).join(', ')+(c.every(e=>rg(e.o2)[1]-rg(e.o2)[0]>10)?' (solo rango amplio)':''):'Sin experimentos'}</title></rect>${c.length?`<text x="${116+j*76}" y="${i*50+36}" style="fill:#1b2440;font-weight:700" font-size="14" text-anchor="middle">${c.length}</text>`:''}`)});
 ['0–10','10–20','20–30','30–40','>40'].forEach((t,j)=>s+=`<text x="${116+j*76}" y="274" fill="#cfd8e6" font-size="12" text-anchor="middle">${t}</text>`);
 return`<svg id="d3" viewBox="0 0 470 300">${s}<text x="280" y="294" fill="#8FA0B8" font-size="11" text-anchor="middle">Oxígeno (% vol)</text></svg>`}
/* ---- catálogo: reemplaza los datos de muestra por el JSON ---- */
function loadCatalog(){
 const mapE=e=>({id:e.id,name:e.name,title:e.title,gravity:e.gravity_g+' g',fuel:e.fuel_type,year:e.year,o2:fmt(e.o2,'%'),pressure:fmt(e.pressure_atm,'atm'),temp:e.temp_c==null?null:e.temp_c+' °C',result:e.result,objective:e.objective,method:null,authors:null,institution:e.institution,data_url:e.data_url,source:{title:e.source_title,url:e.source_url,verified:e.verified},verified:e.verified});
 const ex=FG.EX;ex.length=0;X.forEach(e=>ex.push(mapE(e)));
 E.length=0;X.forEach((e,i)=>E.push({n:e.name+' · '+e.title,m:e.facility,f:e.fuel,g:'0 g · '+(fmt(e.o2,'% O₂')||'O₂ n/d')+' · '+(fmt(e.pressure_atm,'atm')||'P n/d'),r:e.result||'Sin resultado verificado todavía.',i:'abcd'[i%4]}));
 const L=window.__lib;if(!L)return;L.D.length=0;
 X.forEach(e=>L.D.push({n:e.name+' - '+e.title,d:e.type+' · '+e.facility,y:e.year??'n/d',g:'0 g (microgravedad)',f:e.fuel_type,t:e.type,a:e.institution,l:e.objective||'Objetivo aún no verificado en el catálogo.',r:e.result||'Sin resultado verificado todavía.',u:e.source_url,data_url:e.data_url}));
 for(let i=0;L.IMG.length<X.length;i++)L.IMG.push(L.IMG[i]);
 [['x1','f','Combustible'],['x2','g','Gravedad'],['x3','t','Tipo de experimento'],['x4','a','Autor'],['x5','y','Año']].forEach(([id,k,l])=>{$(id).innerHTML='<option value="">'+l+'</option>'+[...new Set(L.D.map(e=>e[k]))].sort().map(x=>'<option>'+x+'</option>').join('')});
 L.draw();L.panel();window.sel&&sel(0)}
/* ---- inicio, datos, simulador, análisis ---- */
function stats(){
 const N=X.length,kn=X.filter(e=>e.o2!=null&&e.pressure_atm!=null).length,C=gapCells().flat(),cov=C.filter(c=>c.length).length;
 const by=k=>X.reduce((m,e)=>(m[e[k]]=(m[e[k]]||0)+1,m),{});
 const kp=qa('#data .kp');[['Experimentos en el catálogo',N],['Con O₂ y presión conocidos',kn+' de '+N],['Celdas O₂×P sin evidencia (0 g)',(C.length-cov)+' de '+C.length],['Cobertura del mapa O₂×P',Math.round(100*cov/C.length)+' %']].forEach(([l,v],i)=>{if(!kp[i])return;kp[i].querySelector('small').textContent=l;kp[i].querySelector('b').textContent=v;const sp=kp[i].querySelector('.sp');sp&&(sp.style.display='none')});
 const box=q('#data .sc3'),h=box.closest('.dc').querySelector('h3');h.lastChild.nodeValue=' Mapa de vacíos · O₂ × presión (0 g)';const ds=h.parentElement.querySelector('.dsel');ds&&ds.remove();
 const ft=by('fuel_type'),g0=X.filter(e=>e.gravity_g==0).length;
 box.innerHTML=gapSvg(gapCells())+'<div class="lg"><div><i style="background:#ff8a2e"></i><span>Con evidencia<br>(n exp.)</span></div><div><i class="hatch" style="background:#a0a9b7"></i><span>Sin datos<br>(rayado)</span></div><div><span>Borde discontinuo:<br>solo rango amplio</span></div>'+Object.entries(ft).map(([k,v])=>`<div><span>${k}<br>${v}</span></div>`).join('')+`<div><span>0 g: ${g0}<br>0.16 g: 0 · 1 g: 0</span></div></div>`;
 const big=q('#home .big');big&&(big.innerHTML=N+' <small>experimentos</small>');
 const gs=qa('#home .gb'),cnt=[g0,X.filter(e=>e.gravity_g==1).length,X.filter(e=>Math.abs(e.gravity_g-.16)<.05).length,0,0];
 gs.forEach((r,i)=>{r.querySelector('i').style.setProperty('--w',(N?100*cnt[i]/N:0)+'%');r.querySelector('b').textContent=cnt[i]});
 const cols=q('#home .cols');cols&&(cols.style.display='none');const cll=q('#home .cl');cll&&(cll.innerHTML=Object.entries(ft).map(([k,v])=>`<span>${k} ${v}</span>`).join(''));
 const kv=q('#data .dg3 .ins p');kv&&(kv.textContent=`Hallazgo calculado: ${C.length-cov} de ${C.length} celdas O₂×presión (0 g) no tienen ningún experimento; no hay ninguno a 0.16 g ni a 1 g.`)}
window.FGE={match,sim(k){const m=match({g,o:+$('o2').value,p:$('pr').value/10}),on=k!='unk'&&m.conf!=null;
 $('cfv').textContent=on?m.conf+' % · '+m.label:'—';$('cfb').style.width=on?m.conf+'%':'0';
 const t=q('#sim .bt3 .cc2:nth-child(3) div[style*="13px"]');t&&(t.textContent=m.covered?'Cercanos: '+m.near.slice(0,3).map(e=>e.name).join(', '):m.reason);
 
 const w=$('why');if(k=='unk'&&!$('pu').checked)w.textContent=m.reason+'. Sin evidencia: no se muestra llama.'}};
const so=window.stateOf;window.stateOf=function(c){if(c.pu)return so(c);const cc={g,o:c.o,p:c.p},m=match(cc),st=m.covered&&stateFrom(m,cc);return st?[st.k,st.src]:['unk',m.covered?'Hay experimentos cercanos, pero ninguno registra el estado de la llama.':'']};
const st0=document.createElement('style');st0.textContent='.fgbk{margin:10px 0;padding:12px 14px;border:1px dashed #8889;border-radius:12px;font-size:12.5px;line-height:1.5;background:repeating-linear-gradient(45deg,#8882 0 6px,transparent 6px 12px)}.fgbk b{color:#FF762E;letter-spacing:.05em}.fgrow{margin:9px 0;line-height:1.5;font-size:14px}.vc.fgm{background:repeating-linear-gradient(45deg,#8882 0 6px,transparent 6px 12px);border:1px dashed #8889}#fgev{max-width:440px}#fgev table{width:100%;font-size:12px;border-collapse:collapse}#fgev td,#fgev th{padding:4px 6px;text-align:left;border-bottom:1px solid #8883}';document.head.append(st0);
const SN={sust:'sostenida',inest:'inestable',deb:'debilitándose',cold:'llama fría',out:'apagada'};
const bk=(t,n)=>`<div class="fgbk"><b>REQUIERE BACKEND</b> · ${t}<br><small>${n}</small></div>`;
let V={};
function parseP(s){const m=String(s).toLowerCase().match(/(\d+(?:[.,]\d+)?)\s*(atm|kpa|bar|psi)?/);if(!m)return null;const v=+m[1].replace(',','.'),u=m[2]||'atm';return u=='kpa'?v/101.325:u=='bar'?v/1.01325:u=='psi'?v/14.696:v}
function parse(t){t=t.toLowerCase();const v={};
 [['metano','metano'],['propano','propano'],['hidr[oó]geno','hidrógeno'],['heptano','heptano'],['metanol','metanol'],['papel|algod[oó]n|tela','algodón'],['pmma|acr[ií]lico','PMMA'],['nomex','Nomex'],['silicona','silicona']].some(([r,n])=>new RegExp(r).test(t)&&(v.fuel=n));
 let m=t.match(/(\d+(?:[.,]\d+)?)\s*%\s*(?:de\s*)?(?:ox|o2|o₂)/)||t.match(/(?:ox[ií]geno|o2|o₂)\D{0,15}(\d+(?:[.,]\d+)?)\s*%/);
 if(m)v.o=+m[1].replace(',','.');else v.oq=/(alt|mucho|elevad)[a-zéíóá ]{0,20}ox|ox[ií]geno (alto|elevado)/.test(t)?'alto':/(poco|baj)[a-zéíóá ]{0,12}ox|ox[ií]geno bajo/.test(t)?'bajo':null;
 m=t.match(/(\d+(?:[.,]\d+)?)\s*(atm|kpa|bar|psi)/);if(m)v.p=parseP(m[0]);else v.pq=/baja presi|presi[oó]n baja|poco aire/.test(t)?'baja':/alta presi|presi[oó]n alta/.test(t)?'alta':null;
 v.g=/marte|marcian/.test(t)?.38:/lunar|luna\b/.test(t)?.16:/microgravedad|\b0 ?g\b|\biss\b|estaci[oó]n espacial|nave|[oó]rbita/.test(t)?0:/tierra|\b1 ?g\b/.test(t)?1:null;
 m=t.match(/ventilaci[oó]n (limitada|baja|alta|nula)|poca ventilaci[oó]n/);v.vent=m?m[0]:null;return v}
const raw={fuel:()=>V.fuel||'',o:()=>V.o??'',p:()=>V.p!=null?(+V.p).toFixed(2):'',g:()=>V.g??'',vent:()=>V.vent||''};
function chips(){q('#ana .vr').innerHTML=[['fuel','Combustible',''],['o','Oxígeno (% O₂)',V.oq?V.oq+' → ¿cuántos %?':''],['p','Presión (atm)',V.pq?V.pq+' → ¿cuántas atm?':''],['g','Gravedad (g)',''],['vent','Ventilación','']].map(([k,l,ph])=>{const v=raw[k]();return`<div class="vc ${v===''&&k!='vent'?'fgm':''}" style="flex-direction:column;align-items:stretch"><small>${l}</small><input data-k="${k}" value="${H(v)}" placeholder="${H(ph||(k=='vent'?'opcional':'falta · escribilo'))}" style="background:transparent;border:0;color:inherit;font:inherit;font-weight:600;width:100%;outline:0"></div>`}).join('')}
q('#ana .vr').addEventListener('change',e=>{const k=e.target.dataset.k,s=e.target.value.trim();if(!k)return;
 if(k=='fuel')V.fuel=s||null;else if(k=='vent')V.vent=s||null;else if(k=='o'){const n=parseFloat(s.replace(',','.'));V.o=isNaN(n)?null:n;isNaN(n)||(V.oq=null)}else if(k=='p'){V.p=s?parseP(s):null;V.p!=null&&(V.pq=null)}else{const n=Number(s.replace(',','.'));V.g=s===''?null:isNaN(n)?(parse('x '+s).g??null):n}
 evaluate(1)});
const gname={1:'1g',0:'0g',.16:'Lunar'};
function evaluate(noChips){
 noChips||chips();
 const c={g:V.g??null,o:V.o??null,p:V.p??null,fuel:V.fuel||null},m=match(c),st=m.covered&&stateFrom(m,c),
  miss=[['g','la gravedad'],['o','el % de oxígeno'],['p','la presión'],['fuel','el combustible']].filter(([k])=>c[k]==null).map(x=>x[1]),can=c.g!=null&&(c.o!=null||c.p!=null);
 if(V.o!=null){$('ao').value=Math.min(100,V.o);}if(V.p!=null){$('ap2').value=Math.min(.6,V.p)}aU();
 qa('#tgl button').forEach(b=>b.classList.toggle('on',gname[V.g]==b.textContent.trim()));
 const g2=q('#ana .evg'),h=q('#ana .evh small'),ph=['analysis-evidence-1','analysis-evidence-2','analysis-evidence-3'];
 h.textContent=(m.covered?m.near.length:0)+' experimentos cercanos';
 g2.innerHTML=m.covered?m.near.slice(0,3).map((e,i)=>`<div class="evc" onclick="sel(${X.indexOf(e)});go('det')"><img src="assets/${ph[i]}.jpg"><b>${H(e.name)}</b><small>${H(e.fuel)} · ${H(fmt(e.o2,'% O₂')||'O₂ n/d')}</small><em>${H(e.facility.split(' ')[0])}</em></div>`).join(''):`<div class="hatch" style="grid-column:1/-1;padding:20px;border-radius:14px;line-height:1.5"><b>INSUFFICIENT EXPERIMENTAL DATA</b><br><small>${H(can?m.reason:'Falta '+miss.join(', '))}</small></div>`;
 q('#ana .conf').textContent='◎ Confianza: '+(m.conf==null?'no calculable':m.conf+' % · '+m.label);
 const names=m.near.slice(0,3).map(e=>e.name).join(', ');let ans,title;
 if(!can){title='Faltan datos';ans=`Todavía no puedo buscar experimentos parecidos: falta ${miss.join(', ')}.${V.oq||V.pq?' Dijiste '+[V.oq&&'oxígeno '+V.oq,V.pq&&'presión '+V.pq].filter(Boolean).join(' y ')+', pero necesito el valor numérico (completalo arriba).':''}`}
 else if(m.covered){title=st?'Llama '+SN[st.k]:'Evidencia cercana sin estado registrado';ans=`Hay ${m.near.length} experimento(s) comparable(s): ${names}. ${st?(st.kind=='Observado'?'Observado en ':'Inferido por cercanía a ')+st.name+': la llama estaría '+SN[st.k]+'.':'Ninguno registra el estado de la llama.'}${miss.length?' Falta '+miss.join(', ')+': el resultado puede cambiar.':''}`}
 else{title='Datos experimentales insuficientes';ans=`No hay experimentos NASA del catálogo para estas condiciones, así que no voy a estimar el resultado. ${m.reason}.`}
 $('rs2').textContent=title;q('#ana .res p').textContent=ans;
 const sim=$('simimg'),s=$('sst');sim.style.filter=st?'':'grayscale(1) brightness(.6)';s.hidden=false;s.textContent='Estado: '+(st?SN[st.k]:'sin evidencia suficiente');s.style.color=st?'':'#A0A9B7';
 let r=q('#fgev');if(!r){r=document.createElement('div');r.id='fgev';q('#ana .res p').after(r)}
 const obs=m.near.slice(0,3).map(e=>e.name+': '+(e.result||'O₂ '+(fmt(e.o2,'%')||'n/d')+', P '+(fmt(e.pressure_atm,'atm')||'n/d')+(e.flow_cm_s?', flujo '+e.flow_cm_s+' cm/s':''))),
  unk=[...miss.map(x=>'falta '+x),'temperatura: el catálogo no la registra','ventilación: no equivale a cm/s de flujo'],
  tech=`<table><tr><th>Experimento</th><th>Similitud</th><th>g</th><th>O₂</th><th>P</th><th>Fuente</th></tr>${m.all.slice(0,6).map(x=>`<tr><td>${H(x.e.name)}</td><td>${Math.round(x.s*100)} %</td><td>${x.e.gravity_g}</td><td>${H(fmt(x.e.o2,'%')||'n/d')}</td><td>${H(fmt(x.e.pressure_atm,'atm')||'n/d')}</td><td><a href="${H(x.e.source_url)}" target="_blank" rel="noopener">enlace</a></td></tr>`).join('')}</table>`;
 r.innerHTML=`<div class="fgrow"><span class="tag t-o">OBSERVADO</span> ${obs.length?H(obs.join(' · ')):'—'}</div><div class="fgrow"><span class="tag t-i">INFERIDO</span> ${st&&st.kind!='Observado'?H(st.src):'—'}</div><div class="fgrow"><span class="tag t-p">PREDICHO</span> Sin modelo validado.${bk('Predicción física del estado de la llama','POST /predict con un modelo validado contra ensayos')}</div><div class="fgrow"><span class="tag t-u">DESCONOCIDO</span> ${H(unk.join(' · '))}</div><div class="fgrow"><b>Resumen de 30 s (tripulación):</b> ${H(title)}. ${m.conf==null?'Confianza no calculable.':'Confianza '+m.label.toLowerCase()+' ('+m.conf+' %).'}</div><details><summary>Vista técnica (ingeniería)</summary>${tech}</details>`;
 const ex=q('#exp .g4 .card:nth-child(2)');if(ex)ex.innerHTML='<h3>Variables del modelo</h3>'+[['Combustible',V.fuel],['Gravedad',V.g!=null?V.g+' g':null],['Oxígeno',V.o!=null?V.o+' %':null],['Presión',V.p!=null?(+V.p).toFixed(2)+' atm':null],['Ventilación',V.vent],['Modelo','Similitud por reglas (sin validar)']].map(([a,b])=>`<div class="rw"><small>${a}</small><span>${H(b??'desconocido')}</span></div>`).join('');
 const vp=q('#exp #vp'),eh=q('#exp #eh');if(vp)vp.innerHTML=bk('Gráfica medido vs modelo','No existe modelo predictivo validado: requiere backend (POST /predict) y series temporales de ensayo');if(eh)eh.innerHTML='<h3 style="font-size:15px">Experimentos ordenados por similitud</h3>'+tech;
 const pm=q('#exp .card p.mut.mono');pm&&pm.remove();
 const hb=qa('#home .ic b'),hp=qa('#home .ic p');if(hb[0])hb[0].textContent=title;if(hb[1])hb[1].textContent=m.covered?'Con evidencia cercana':'Sin experimentos registrados';if(hb[2])hb[2].textContent=miss.length?'Agregar '+miss[0]:'Revisar la evidencia';
 if(hp[0])hp[0].lastChild.nodeValue=miss.length?'Faltan: '+miss.join(', '):'Confianza '+m.label.toLowerCase();if(hp[1])hp[1].lastChild.nodeValue=m.covered?m.near.length+' experimento(s) cercano(s)':'Vacío de datos';if(hp[2])hp[2].lastChild.nodeValue=m.conf==null?'Para poder calcular confianza':'Mejorar confianza'}
function sync(){V.o=+$('ao').value;V.p=+$('ap2').value;const b=qa('#tgl button').find(x=>x.classList.contains('on'));V.g={'1g':1,'0g':0,'Lunar':.16}[b.textContent.trim()];V.oq=V.pq=null;evaluate()}
['input','click'].forEach(ev=>q('#ana').addEventListener(ev,e=>{if(e.target.closest('#ao,#ap2,#tgl'))setTimeout(sync,0)}));
window.analyze=function(){if(!$('ana').classList.contains('on'))go('ana');const hq=$('q')&&$('q').value.trim();if(hq){$('sq').value=hq;$('q').value=''}
 const st=qa('.stp div'),t=$('stt');V=parse($('sq').value);chips();st.forEach(d=>d.classList.add('w'));t.textContent='● Analizando…';
 st.forEach((d,i)=>setTimeout(()=>{d.classList.remove('w');if(i==1)evaluate(1);if(i==3){t.textContent='● Completado · reglas locales (sin IA)';const v=$('sq').value.trim().slice(0,60);v&&$('hl').insertAdjacentHTML('afterbegin','<div><span>'+H(v)+'</span><span class="mono mut">ahora</span></div>')}},(i+1)*450))};
function init(){V=parse($('sq').value);evaluate();
 q('#ana .ar2').insertAdjacentHTML('afterend',bk('Interpretar cualquier frase (NLU)','POST /analyze: hoy se usan reglas locales para combustible, O₂, presión y gravedad'));
 const gb=q('#ana .gb2');gb&&(gb.onclick=()=>q('#ana .vr input').focus());
 const inf=q('#ana .inf p');inf&&(inf.textContent='NASA ha señalado que estos datos también ayudan a mejorar las pruebas de materiales usados en casas, oficinas y aviones.')}
function placeholders(){const set=(s,h)=>{const e=q(s);e&&(e.innerHTML=h)};
 set('#data .tr',bk('Tendencias temporales de combustión','GET /stats/trends: serie por fecha desde la base PSI completa'));
 set('#data .mp',bk('Mapa de cobertura por instalación','GET /stats/coverage: instalaciones, misiones y fechas de cada experimento'));
 set('#data .hm2',bk('Correlaciones entre variables','POST /stats/correlations: hoy solo 4 ensayos tienen O₂ y presión; hacen falta muchos más ensayos'));
 qa('#data .dsel').forEach(x=>x.remove());
 const T={ana:'CATÁLOGO LOCAL · REGLAS',sim:'CATÁLOGO LOCAL · REGLAS',lib:'CATÁLOGO LOCAL',data:'CATÁLOGO LOCAL',det:'FICHA · CATÁLOGO LOCAL',cmpv:'CATÁLOGO LOCAL'};
 Object.entries(T).forEach(([v,t])=>qa('#'+v+' .tag.t-u').forEach(x=>{if(/MUESTRA/.test(x.textContent))x.textContent=t}));
 [['#hl','Sin análisis todavía'],['#rl','Sin reportes todavía']].forEach(([i,t])=>{const e=q(i);e&&(e.innerHTML='<div><span class="mut">'+t+'</span></div>')})}
FG.api.chat=async m=>{const s=m.toLowerCase(),A=(t,l,r)=>({answerable:true,sections:[{title:'Respuesta',text:t},{title:'Límites',text:l}],refs:r}),n0=X.filter(e=>e.gravity_g==0),k4=n0.filter(e=>e.o2!=null&&e.pressure_atm!=null).length;
 if(/llama fr[ií]a|cool|fr[ií]a/.test(s))return A('En FLEX, cuando se apagó la llama visible de gotas grandes de heptano, la gota siguió ardiendo con una llama fría que las cámaras no veían.','Se dedujo por el quemado sostenido; no se vio directamente.',['flex']);
 if(/ox[ií]geno|o2|l[ií]mite|apag/.test(s))return A('En FLEX el índice límite de oxígeno fue ≈ 12–14 % para metanol y ≈ 15–17 % para heptano (según el diluyente), con presiones de 0.7 a 3 atm.','Solo gotas líquidas en microgravedad; no se extrapola a sólidos.',['flex']);
 if(/saffire|nave|cygnus|presi[oó]n|cabina/.test(s))return A('Saffire-IV, V y VI quemaron materiales a 100.0 kPa con 22.0 % O₂, 70.7 kPa con 26.2 % y 54–55 kPa con 28.8–31.0 %, con flujo de 20 cm/s.','Son ensayos de materiales concretos (SIBAL, algodón, PMMA), no un mapa continuo.',['saffire4','saffire5','saffire6']);
 if(/luna|lunar|marte|tierra|1 ?g/.test(s))return A('El catálogo no tiene ningún experimento a 0.16 g, 0.38 g ni 1 g: es un vacío de datos.',`El catálogo local tiene ${X.length} experimentos; la base completa de NASA PSI puede tener más.`,[]);
 if(/micro|0 ?g|gravedad|iss|estaci/.test(s))return A(`El catálogo tiene ${n0.length} experimentos a 0 g (ISS y Cygnus); solo ${k4} registran O₂ y presión.`,'Faltan los datos completos de PSI.',['flex','saffire4','sofie']);
 if(/fireguard|qu[eé] es/.test(s))return A('FIREGUARD AI cruza tu escenario con experimentos NASA de combustión y muestra en qué se basa, o que no hay evidencia.','Prototipo; la generación libre de respuestas requiere backend.',[]);
 return{answerable:false,sections:[],refs:[]}};
(location.protocol=='file:'?Promise.reject():fetch('data/experiments.json').then(r=>r.ok?r.json():Promise.reject())).catch(()=>window.FG_DATA).then(d=>{X=d.experiments;loadCatalog();stats();placeholders();init()}).catch(e=>console.error('No se pudo cargar experiments.json',e));
})();
