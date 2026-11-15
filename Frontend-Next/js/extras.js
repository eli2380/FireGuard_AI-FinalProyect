/* FIREGUARD AI · módulos nuevos sobre el diseño existente: servicio API (simulado), i18n, asistente,
   comparador dinámico, ficha estructurada, evidencia, análisis y estados de carga/vacío/error. */
(function(){
const q=(s,r=document)=>r.querySelector(s),qa=(s,r=document)=>[...r.querySelectorAll(s)];
const E=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const CFG=Object.assign({API_URL:'',TIMEOUT:8000,LATENCY:600},window.FG_CONFIG||{});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
/* ---------- i18n centralizado (ES por defecto; claves = texto en español) ---------- */
const D={'Inicio':'Home','Análisis':'Analysis','Simulador':'Simulator','Experimentos':'Experiments','Inteligencia de Datos':'Data Intelligence','Configuración':'Settings','Asistente IA':'AI Assistant','Análisis con IA':'AI Analysis','Comparador de escenarios':'Scenario comparator','Detalle de experimento':'Experiment detail','Escenario':'Scenario','Resultado':'Result','Evidencia científica':'Scientific evidence','Simulación':'Simulation','Estado del análisis':'Analysis status','Cámara y controles':'Chamber and controls','Estado y evidencia':'Status and evidence','Biblioteca':'Library','Ficha del experimento':'Experiment sheet','Vista general':'Overview','Estadísticas':'Statistics','Mapa de conocimiento':'Knowledge map','Correlaciones':'Correlations','Apariencia':'Appearance','Modo Misión':'Mission mode','Asistente científico':'Scientific assistant','Enviar':'Send','Escribe tu pregunta…':'Type your question…','DESDE CATÁLOGO LOCAL':'LOCAL CATALOG ANSWERS','Cargando…':'Loading…','Sin resultados con estos filtros.':'No results for these filters.','Reintentar':'Retry','No disponible':'Not available','Pendiente de verificar':'Pending verification','Verificado':'Verified','Volver al catálogo':'Back to catalog','Experimentos relacionados':'Related experiments','Elige 2 a 4 experimentos para comparar':'Pick 2 to 4 experiments to compare','Criterio':'Criterion','Gravedad':'Gravity','Combustible':'Fuel','Oxígeno':'Oxygen','Presión':'Pressure','Temperatura':'Temperature','Año':'Year','Fuente':'Source','Diferencia':'Differs','Solo cálculo propio, sin backend: visualización por reglas heurísticas, no simulación física validada.':'Front-end only: rule-based visualization, not a validated physical simulation.','Respuesta':'Answer','Límites':'Limits','Evidencia':'Evidence','Confianza':'Confidence','No calculada':'Not computed','No puedo responder eso con la información disponible.':'I cannot answer that with the available information.'};
Object.assign(D,window.FG_I18N_EN||{});let lang='es';try{lang=localStorage.getItem('fg_lang')||'es'}catch(e){}
const T=s=>lang=='en'&&D[s]||s;
function walk(){const w=document.createTreeWalker(q('.app'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||/SCRIPT|STYLE/.test(p.tagName))continue;if(n.__es===undefined){const t=n.nodeValue.trim();if(!D[t])continue;n.__es=n.nodeValue}const t0=n.__es.trim();n.nodeValue=lang=='en'&&D[t0]?n.__es.replace(t0,D[t0]):n.__es}}
function setLang(l){lang=l;try{localStorage.setItem('fg_lang',l)}catch(e){}document.documentElement.lang=l;walk();render()}
/* ---------- datos simulados (NINGÚN dato verificado todavía; null = no disponible) ---------- */
const EX=[['flex','FLEX','Combustión de gotas líquidas','Microgravedad (ISS)','Líquido',2019],['sofie','SoFIE','Combustibles sólidos','Microgravedad (ISS)','Sólido',2017],['bass','BASS','Quemado y supresión de sólidos','Microgravedad (ISS)','Sólido',2016],['dtc','Drop Tower Combustion','Combustión en caída libre','Caída libre (0 g)',null,2014],['saffire','Saffire','Incendio en nave espacial','Microgravedad (nave)','Sólido',2013],['iss','ISS Combustion Study','Estudio de combustión','Microgravedad (ISS)',null,2008]]
.map(([id,name,title,gravity,fuel,year])=>({id,name,title,gravity,fuel,year,o2:null,pressure:null,temp:null,result:null,objective:null,method:null,authors:null,institution:'NASA (por confirmar)',source:{title:'NASA Physical Sciences Informatics',url:'https://psi.nasa.gov',verified:false},verified:false}));
let fail=false;
async function mock(path,b){await sleep(CFG.LATENCY);if(fail){fail=false;throw new Error('Error simulado del servidor (503)')}
 if(path=='/experiments')return EX;
 if(path.startsWith('/experiments/')){const e=EX.find(x=>x.id==path.split('/')[2]);if(!e)throw new Error('No encontrado (404)');return e}
 if(path=='/analyze'){const s=(b.text||'').toLowerCase(),has=r=>r.test(s),miss=[];
  if(!has(/metano|propano|hidr[oó]geno|heptano|combustible/))miss.push('Combustible');if(!has(/ox[ií]geno|o2|o₂/))miss.push('Oxígeno');if(!has(/presi[oó]n|atm/))miss.push('Presión');if(!has(/lunar|0 ?g|1 ?g|microgravedad|tierra|gravedad/))miss.push('Gravedad');
  return{calculated:[],estimated:[{k:'Estado de combustión',v:miss.includes('Oxígeno')?'Indeterminado':'Llama sostenida (regla heurística)'}],unavailable:miss,evidence:EX.filter(e=>has(/s[oó]lid|papel/)?e.fuel=='Sólido':has(/gota|l[ií]quid|heptano/)?e.fuel=='Líquido':true).slice(0,3).map(e=>e.id),confidence:null}}
 if(path=='/chat'){const s=b.message.toLowerCase(),A=(t,r,refs)=>({answerable:true,sections:[{title:'Respuesta',text:t},{title:'Límites',text:r}],refs});
  if(/micro|0 ?g|gravedad/.test(s))return A('En microgravedad no hay convección natural: la llama tiende a ser más esférica y el oxígeno llega sobre todo por difusión.','Explicación general; falta citar la publicación concreta.',['flex','dtc','iss']);
  if(/ox[ií]geno|o2/.test(s))return A('Con menos oxígeno la llama se debilita o se apaga. El umbral depende del combustible, la presión y la gravedad.','No hay un valor único; los umbrales requieren datos verificados.',['flex','sofie']);
  if(/azul|color/.test(s))return A('El azul suele asociarse a combustión más completa; en microgravedad la llama puede verse azulada.','Depende del combustible y de las condiciones.',['dtc']);
  if(/fireguard|qu[eé] es/.test(s))return A('FIREGUARD AI explora la combustión en microgravedad con datos de experimentos de la NASA.','Prototipo: datos de muestra, sin backend real.',[]);
  return{answerable:false,sections:[],refs:[]}}
 throw new Error('Endpoint desconocido')}
async function req(path,b){if(!CFG.API_URL)return mock(path,b);const c=new AbortController(),t=setTimeout(()=>c.abort(),CFG.TIMEOUT);
 try{const r=await fetch(CFG.API_URL+path,{method:b?'POST':'GET',headers:{'Content-Type':'application/json'},body:b?JSON.stringify(b):undefined,signal:c.signal});if(!r.ok)throw new Error('HTTP '+r.status);return await r.json()}catch(e){throw e.name=='AbortError'?new Error('Tiempo de espera agotado'):e}finally{clearTimeout(t)}}
window.FG={EX,req,T,lang:()=>lang,onLang:[],config:CFG,failNext:()=>{fail=true},setLang,api:{experiments:()=>req('/experiments'),experiment:id=>req('/experiments/'+id),analyze:b=>req('/analyze',b),chat:m=>req('/chat',{message:m})}};
const nd=v=>v?E(v):`<span class="fgn0">${T('No disponible')}</span>`,vc=v=>`<span class="fgv ${v?'ok':''}">${T(v?'Verificado':'Pendiente de verificar')}</span>`,byId=id=>EX.find(e=>e.id==id);
const refs=ids=>ids.map(id=>byId(id)).filter(Boolean).map(e=>`<a class="fgc2" href="${e.source.url}" target="_blank" rel="noopener">${E(e.name)} · ${T(e.verified?'Verificado':'Pendiente de verificar')}</a>`).join('');
/* ---------- Asistente (vista + menú nuevo) ---------- */
const det=q('#det'),chat=document.createElement('main');chat.className='view z';chat.id='chat';
chat.innerHTML='<div class="vh"><h2></h2><span class="tag t-u"></span></div><div class="card fgch"><div id="cm" class="cm"></div><div class="ci"><input id="cin" maxlength="300" autocomplete="off"><button class="btn" id="csb"></button></div></div>';
det.parentNode.insertBefore(chat,det);
const nb=q('#sbn [data-v="data"]'),cb=nb.cloneNode(true);cb.dataset.v='chat';cb.classList.remove('on');cb.querySelector('svg').innerHTML='<path d="M4 4h16v12H8l-4 4z"/>';cb.lastChild.nodeValue='Asistente IA';cb.onclick=()=>go('chat');nb.after(cb);
const hist=[];
function bot(a){return a.answerable?a.sections.map(s=>`<b>${T(s.title)}</b><p>${E(T(s.text))}</p>`).join('')+`<div>${refs(a.refs)}</div><small class="fgn0">${a.refs.length?'Construida solo con el catálogo local · generación libre: requiere backend (POST /chat)':''}</small>`:`<p>${T('No puedo responder eso con la información disponible.')}</p>`}
function msg(c,h){const d=document.createElement('div');d.className='bm '+c;d.innerHTML=h;q('#cm').append(d);d.scrollIntoView({block:'end'});return d}
async function send(){const i=q('#cin'),t=i.value.trim();if(!t)return;i.value='';msg('u',E(t));hist.push({r:'u',t});const l=msg('b','<span class="dots"><i></i><i></i><i></i></span>');i.disabled=q('#csb').disabled=true;
 try{const a=await FG.api.chat(t);l.innerHTML=bot(a);hist.push({r:'b',a})}catch(e){l.innerHTML=`<p>⚠ ${E(e.message)}</p><button class="btn" id="rt">${T('Reintentar')}</button>`;q('#rt').onclick=()=>{l.remove();i.value=t;send()}}
 i.disabled=q('#csb').disabled=false;i.focus()}
q('#csb').onclick=send;q('#cin').onkeydown=e=>e.key=='Enter'&&send();
/* ---------- Comparador dinámico ---------- */
let sel=['flex','saffire5'];
function cmp(){const v=q('#cmpv');qa(':scope>:not(.vh)',v).forEach(x=>x.remove());
 const rows=[['Gravedad','gravity'],['Combustible','fuel'],['Oxígeno','o2'],['Presión','pressure'],['Temperatura','temp'],['Resultado','result'],['Año','year']],S=sel.map(byId).filter(Boolean);
 const w=document.createElement('div');w.className='fgx';
 w.innerHTML=`<div class="fgintro"><span class="tag t-u">DEMO · SIN BACKEND</span><h3>${T('Saber más · ¿Qué significa esto?')}</h3><p>${T('En el espacio el fuego no se comporta como en la Tierra: la llama es más redonda y puede seguir ardiendo de formas que no esperamos. Aquí puedes comparar experimentos reales de la NASA para ver en qué se parecen y en qué no.')}</p><h4>${T('Estado del análisis: los 4 pasos')}</h4><ol><li><b>${T('Interpretación')}</b> · ${T('detecta lo clave de tu relato (combustible, oxígeno, presión, lugar) y te lo muestra para que lo corrijas o agregues más.')}</li><li><b>${T('Búsqueda')}</b> · ${T('revisa si alcanza la información y te pide lo que falte; si no hay experimentos parecidos, lo dice y no inventa nada.')}</li><li><b>${T('Análisis')}</b> · ${T('elige los experimentos más parecidos y arma una respuesta corta con su nivel de confianza.')}</li><li><b>${T('Resultado')}</b> · ${T('primero la respuesta, después las pruebas: cada experimento usado, con sus condiciones y el enlace a los datos originales.')}</li></ol><p class="mut">${T('Hoy el avance es una animación de demostración: todavía no hay servidor (POST /analyze pendiente). Preferimos decir «no sabemos» a adivinar: lo que el catálogo no registra aparece como «No disponible».')}</p><h4>${T('Cómo leer la comparación')}</h4><p>${T('Las filas marcadas «Diferencia» son donde los experimentos no coinciden. Cada fuente indica si está verificada o pendiente, para que puedas comprobarlo tú mismo.')}</p></div><h3>${T('Elige 2 a 4 experimentos para comparar')}</h3><div class="fgp">${EX.map(e=>`<button class="fgc2 ${sel.includes(e.id)?'on':''}" data-id="${e.id}">${E(e.name)}</button>`).join('')}</div><div class="fgt" style="grid-template-columns:150px repeat(${S.length},1fr)"><b>${T('Criterio')}</b>${S.map(e=>`<b>${E(e.name)}</b>`).join('')}${rows.map(([l,k])=>{const d=new Set(S.map(e=>e[k]??null)).size>1;return`<span class="${d?'df':''}">${T(l)}${d?` <em>${T('Diferencia')}</em>`:''}</span>`+S.map(e=>`<span class="${d?'df':''}">${nd(e[k])}</span>`).join('')}).join('')}<span>${T('Fuente')}</span>${S.map(e=>`<span><a href="${e.source.url}" target="_blank" rel="noopener">${E(e.source.title)}</a><br>${vc(e.source.verified)}</span>`).join('')}</div>`;
 v.append(w);qa('.fgp button',w).forEach(b=>b.onclick=()=>{const i=sel.indexOf(b.dataset.id);if(i>=0){if(sel.length>2)sel.splice(i,1)}else if(sel.length<4)sel.push(b.dataset.id);cmp()})}
/* ---------- Ficha estructurada (se agrega a la existente) ---------- */
function ficha(){const dd=q('#dd'),n=(q('#dett').textContent+' '+dd.textContent).toLowerCase();if(!dd||dd.querySelector('.fgx'))return;
 const e=EX.find(x=>n.includes(x.name.toLowerCase()))||EX.find(x=>n.includes(x.id));if(!e)return;
 const R=[['Objetivo',e.objective],['Metodología',e.method],['Autores',e.authors],['Institución',e.institution],['Año',e.year],['Resultados',e.result]],d=document.createElement('div');d.className='fgx';
 d.innerHTML=`<h3>${E(e.name)} · ${vc(e.verified)}</h3>${R.map(([l,v])=>`<div class="rw"><small>${l}</small><span>${nd(v)}</span></div>`).join('')}<div class="rw"><small>${T('Fuente')}</small><span><a href="${e.source.url}" target="_blank" rel="noopener">${E(e.source.title)}</a> ${vc(e.source.verified)}</span></div><div class="rw"><small>Datos</small><span><a href="${e.data_url||'https://psi.nasa.gov/'}" target="_blank" rel="noopener">Portal NASA PSI</a> · <em class="fgn0">enlace por experimento: requiere backend/scraper de PSI</em></span></div><h3 style="margin-top:14px">${T('Experimentos relacionados')}</h3><div>${EX.filter(x=>x.id!=e.id&&(x.fuel==e.fuel||x.gravity==e.gravity)).slice(0,3).map(x=>`<span class="fgc2">${E(x.name)}</span>`).join('')}</div><button class="btn" style="margin-top:14px" onclick="go('lib')">← ${T('Volver al catálogo')}</button>`;dd.append(d)}
new MutationObserver(ficha).observe(q('#dd'),{childList:true});
/* ---------- Catálogo: carga, error, vacío ---------- */
const st=document.createElement('div');st.className='fgs';q('#xg').before(st);let loaded=0;
function empty(){if(st.dataset.m=='load'||st.dataset.m=='err')return;const e=!q('#xg').children.length;st.dataset.m=e?'empty':'';st.textContent=e?T('Sin resultados con estos filtros.'):''}
new MutationObserver(empty).observe(q('#xg'),{childList:true});
async function loadLib(){if(loaded)return;st.dataset.m='load';st.textContent=T('Cargando…');try{await FG.api.experiments();loaded=1;st.dataset.m='';st.textContent='';empty()}catch(e){st.dataset.m='err';st.innerHTML=`⚠ ${E(e.message)} <button class="btn">${T('Reintentar')}</button>`;q('button',st).onclick=loadLib}}
/* ---------- Análisis (servicio simulado + evidencia) ---------- */
function ana(){const g=q('#ana .ag'),res=g.children[1],evc=g.children[2],btn=qa('#ana button').find(b=>/Analizar escenario/.test(b.textContent));
 const ev=document.createElement('div');ev.className='fgx';ev.innerHTML=`<h3>Criterio provisional de evidencia</h3><p class="fgn0">Ausente: 0 fuentes verificadas · Limitada: 1 · Sólida: 2 o más · Contradictoria: resultados discrepantes. Hoy ninguna fuente está verificada, por eso no se muestran porcentajes de confianza.</p>${EX.map(e=>`<div class="rw"><span>${E(e.name)}</span><span>${vc(e.source.verified)} · Evidencia: ausente</span></div>`).join('')}`;evc.append(ev);
 }
/* ---------- Simulador: aviso de modelo ---------- */
function sim(){if(q('#sim .fgn'))return;const n=document.createElement('div');n.className='fgn fgx';n.innerHTML=`<b>Visualización heurística</b> · ${T('Solo cálculo propio, sin backend: visualización por reglas heurísticas, no simulación física validada.')}<details><summary>Supuestos y límites del modelo</summary><p class="fgn0">El estado de la llama se decide con reglas del frontend (oxígeno, presión, gravedad). No hay ecuaciones validadas ni comparación con datos experimentales. Pendiente: definir el modelo científico y validarlo.</p></details>`;q('#sim .mt').after(n)}
/* ---------- Router y render ---------- */
function render(){FG.onLang.forEach(f=>f());cmp();q('#chat h2').textContent=T('Asistente científico');q('#chat .tag').textContent=T('DESDE CATÁLOGO LOCAL');q('#cin').placeholder=T('Escribe tu pregunta…');q('#csb').textContent=T('Enviar');if(!q('#cm').children.length)msg('b',`<p>${lang=='en'?'Ask about combustion in microgravity. Answers come from the local catalog only.':'Pregunta sobre combustión en microgravedad. Respondo solo con el catálogo local; la generación libre requiere backend.'}</p>`)}
const og=window.go;window.go=function(v){og(v);({lib:loadLib,cmpv:cmp,sim,chat:()=>q('#cin').focus()}[v]||(()=>{}))();if(v=='chat')q('#sbn [data-v="chat"]').classList.add('on')};
/* Menú de idiomas (flecha del header del Home). Para añadir otro idioma: agregarlo aquí y crear su diccionario. */
const LANGS=[['es','Español','ES'],['en','English','EN']];
const lgm=document.createElement('div');lgm.className='lgm';lgm.setAttribute('role','menu');lgm.hidden=true;
lgm.innerHTML=LANGS.map(([c,n,s])=>`<button type="button" role="menuitemradio" data-l="${c}"><b>${s}</b><span>${n}</span><i>✓</i></button>`).join('');
document.body.appendChild(lgm);
let lgT=null;
function lgMark(){lgm.querySelectorAll('button').forEach(b=>{const on=b.dataset.l==lang;b.classList.toggle('on',on);b.setAttribute('aria-checked',on)});qa('.lang-m span').forEach(s=>s.textContent=lang.toUpperCase())}
function lgClose(){lgm.hidden=true;qa('.lg-trg').forEach(t=>{t.classList.remove('open');t.setAttribute('aria-expanded','false')});lgT=null}
function lgOpen(t){lgT=t;lgMark();lgm.hidden=false;const r=t.getBoundingClientRect();lgm.style.top=Math.round(r.bottom+8)+'px';lgm.style.right=Math.max(8,Math.round(innerWidth-r.right-4))+'px';t.classList.add('open');t.setAttribute('aria-expanded','true')}
qa('.lg-trg').forEach(t=>t.addEventListener('click',e=>{e.stopPropagation();lgT===t?lgClose():(lgClose(),lgOpen(t))}));
lgm.addEventListener('click',e=>{const b=e.target.closest('button[data-l]');if(!b)return;setLang(b.dataset.l);lgMark();lgClose()});
document.addEventListener('click',e=>{if(!lgm.hidden&&!lgm.contains(e.target))lgClose()});
document.addEventListener('keydown',e=>{if(e.key=='Escape'&&!lgm.hidden){const t=lgT;lgClose();t&&t.focus()}});
addEventListener('resize',lgClose);lgMark();
ana();render();if(lang=='en')walk();let tm;new MutationObserver(()=>{if(lang!='en')return;clearTimeout(tm);tm=setTimeout(walk,60)}).observe(q('.app'),{childList:true,subtree:true});
})();
