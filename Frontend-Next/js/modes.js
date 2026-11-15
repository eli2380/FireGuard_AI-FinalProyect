/* Modos de llama + llama animada en vivo (canvas).
   La llama se genera con partículas: se mueve como fuego y, al cambiar de modo,
   color, tamaño, ritmo y forma se transforman poco a poco (≈1 s).
   Es una vista ilustrativa del modo elegido; la confianza sigue calculándose con el catálogo. */
(function(){
const $=id=>document.getElementById(id);
const MSG={
 sust:'Modo Sostenida: la llama se mantiene estable y brillante.',
 inest:'Modo Inestable: la llama oscila cerca del límite de combustión.',
 deb:'Modo Debilitándose: menos oxígeno reduce la intensidad y el tamaño de la llama.',
 cold:'Modo Llama Fría: reacción muy débil, casi sin llama visible.',
 out:'Modo Apagada: no hay combustión sostenida.'
};
window.fgMode=null;
/* #pz es un botón con ese id: el navegador lo expone como window.pz (truthy) y la animación quedaba en pausa. */
window.pz=false;
const ch=$('chambers'); if(!ch||!$('sts')||typeof Ch==='undefined') return;

/* ---- estado elegido (modo fijado o calculado con evidencia) ---- */
const prev=window.stateOf;
window.stateOf=function(c){
  const r=(window.fgMode&&!c.pu)?[window.fgMode,MSG[window.fgMode]]:prev(c);
  ch.dataset.k=r[0];
  return r;
};
$('sts').addEventListener('click',e=>{const b=e.target.closest('[data-k]');if(b)window.fgMode=b.dataset.k});
['o2','pr','tp','vn','pu'].forEach(id=>{const el=$(id);el&&el.addEventListener('input',()=>{window.fgMode=null})});

/* ---- parámetros de cada modo: colores núcleo/medio/borde, tamaño, ritmo, parpadeo ---- */
const PAL={
 sust :{c:[255,205,110],m:[255,130,25], e:[225,50,8], a:1,  H:1,   W:1,   rate:1,   flick:.12,sway:1,  emb:1},
 inest:{c:[255,238,150],m:[255,205,60], e:[255,140,20],a:1,  H:.92, W:.95, rate:1,   flick:.6, sway:2.8,emb:1.6},
 deb  :{c:[225,240,255],m:[76,158,255], e:[24,70,210], a:.9, H:.5,  W:.7,  rate:.6,  flick:.28,sway:1.3,emb:0},
 cold :{c:[240,228,255],m:[167,122,255],e:[90,45,180], a:.5, H:.55, W:1.15,rate:.45, flick:.08,sway:.5, emb:0},
 out  :{c:[150,155,165],m:[110,115,125],e:[70,75,85],  a:.26,H:.22, W:.8,  rate:.35, flick:.1, sway:.8, emb:0},
 unk  :{c:[190,195,205],m:[150,155,165],e:[100,105,115],a:.5, H:.85, W:1,   rate:.7,  flick:.05,sway:.6, emb:0}
};
const NUM=['a','H','W','rate','flick','sway','emb'];
const mix=(a,b,t)=>[a[0]+(b[0]-a[0])*t|0,a[1]+(b[1]-a[1])*t|0,a[2]+(b[2]-a[2])*t|0];
const lerp=(a,b,k)=>a+(b-a)*k;

/* foto de la cámara: 833×411, la llama real está en x≈433, y≈52–292 */
const IW=833,IH=411,FX=433,FB=292;

Ch.prototype.draw=function(t,k,gv){
  const c=this.c;
  if(c.clientWidth&&(c.width!==c.clientWidth||c.height!==c.clientHeight)){c.width=c.clientWidth;c.height=c.clientHeight;this.hole=0}
  const w=c.width,h=c.height; if(!w||!h) return;
  const x=c.getContext('2d'),dt=Math.min(64,this.lt?Math.max(1,t-this.lt):16.7),f=dt/16.7; this.lt=t;
  const T=PAL[k]||PAL.sust,rt=gv==0?.45:gv<.5?.2:0;
  if(!this.P){this.P={c:T.c.slice(),m:T.m.slice(),e:T.e.slice(),r:rt};NUM.forEach(n=>this.P[n]=T[n]);this.p=[]}
  const P=this.P,kk=1-Math.exp(-dt/320);
  P.c=mix(P.c,T.c,kk);P.m=mix(P.m,T.m,kk);P.e=mix(P.e,T.e,kk);P.r=lerp(P.r,rt,kk);NUM.forEach(n=>P[n]=lerp(P[n],T[n],kk));
  /* misma ubicación que la foto (cover) para que la llama quede centrada en la cámara */
  const s=Math.max(w/IW,h/IH),ox=(w-IW*s)/2,oy=(h-IH*s)/2,cx=ox+FX*s,base=oy+(FB+14)*s;
  /* la foto original tiene la llama pegada: abrimos un hueco suave para que solo se vea la llama animada */
  if(c.id=='c1'&&!this.hole){const ph=c.parentElement.querySelector('.ph1');if(ph){const m=`radial-gradient(ellipse ${260*s}px ${340*s}px at ${cx}px ${oy+172*s}px,transparent 48%,#000 100%)`;ph.style.webkitMaskImage=m;ph.style.maskImage=m}this.hole=1}
  const fl=1+P.flick*(Math.sin(t*.011)*.5+Math.sin(t*.027+1.3)*.3+(Math.random()-.5)*.4);
  const H=255*s*P.H*(1.12-.3*P.r)*fl,W=265*s*P.W*(.9+.4*P.r);
  /* nacen partículas */
  let n=P.rate*f*12;n=Math.floor(n)+(Math.random()<n%1?1:0);
  for(let i=0;i<n;i++){
    const a=Math.random()*6.283,r=Math.sqrt(Math.random()),d=.011+Math.random()*.012;
    this.p.push({x:cx+Math.cos(a)*r*W*.3*(.6+.4*P.r),y:base-H*.1*P.r-Math.random()*H*.14+Math.sin(a)*r*W*.25*P.r,
      vx:(Math.random()-.5)*.8+Math.cos(a)*P.r*W*d*.45,
      vy:-(H*d*(1-P.r*.3))*(.85+Math.random()*.45)+Math.sin(a)*P.r*W*d*.45,
      l:1,d,s:W*(.07+Math.random()*.09),ph:Math.random()*6.283,e:0})}
  if(P.emb>.05&&Math.random()<.07*P.emb*f){const sz=1.3*s;this.p.push({x:cx+(Math.random()-.5)*W*.5,y:base-H*(.3+Math.random()*.4),vx:(Math.random()-.5)*(.5+P.r*1.5),vy:-(.5+Math.random()*1.6)*(1-P.r*.7)*s,l:1.2,d:.009,s:sz,ph:0,e:1})}
  /* dibujar */
  x.clearRect(0,0,w,h);x.globalCompositeOperation='lighter';
  if(P.a*P.H>.06){const gy=base-H*.45*(1-.5*P.r),g=x.createRadialGradient(cx,gy,0,cx,gy,H*1.3);g.addColorStop(0,`rgba(${P.m},${.11*P.a})`);g.addColorStop(1,`rgba(${P.m},0)`);x.fillStyle=g;x.fillRect(0,0,w,h)}
  const out=[];
  for(const p of this.p){
    p.x+=(p.vx+P.sway*Math.sin(t*.005+p.y*.03+p.ph)*.9)*f;p.y+=p.vy*f;p.vx*=Math.pow(.985,f);
    if(!p.e){p.x+=(cx-p.x)*.03*(1-P.r*.6)*f;p.s*=Math.pow(.989,f)}
    p.l-=p.d*f; if(p.l<=0) continue; out.push(p);
    const l=Math.min(1,p.l);let col,al;
    if(p.e){col=P.c;al=Math.min(1,p.l)*P.a*.9}
    else{col=l>.55?mix(P.c,P.m,(1-l)/.45):mix(P.m,P.e,(.55-l)/.55);al=P.a*Math.min(1,l*1.5)*.068}
    const g=x.createRadialGradient(p.x,p.y,0,p.x,p.y,p.s);
    g.addColorStop(0,`rgba(${col},${al})`);g.addColorStop(.3,`rgba(${col},${al*.85})`);g.addColorStop(1,`rgba(${col},0)`);x.fillStyle=g;x.fillRect(p.x-p.s,p.y-p.s,p.s*2,p.s*2);
  }
  this.p=out;x.globalCompositeOperation='source-over';
};

/* ---- capas y tinte de la cámara ---- */
const st=document.createElement('style');
st.textContent=`
#chambers:not(.two) #c1{display:block!important}
#sim .ch canvas{position:absolute;inset:0;width:100%;height:100%;z-index:1;mix-blend-mode:screen;pointer-events:none}
#sim .unh{z-index:2}#sim .ch .cap,#sim .ch .msg,#sim .ch .ov{z-index:3}
#chambers .ph2{display:none!important}
#chambers .ph1{transition:filter .9s ease}
#chambers[data-k=inest] .ph1{filter:hue-rotate(28deg) saturate(1.3) brightness(1.1)!important}
#chambers[data-k=deb] .ph1{filter:hue-rotate(195deg) saturate(1.2) brightness(.8)!important}
#chambers[data-k=cold] .ph1{filter:hue-rotate(245deg) saturate(1.1) brightness(.65)!important}
#chambers[data-k=out] .ph1{filter:grayscale(1) brightness(.35)!important}
#chambers[data-k=unk] .ph1{filter:grayscale(1) brightness(.6)!important}
`;
document.head.appendChild(st);
})();
