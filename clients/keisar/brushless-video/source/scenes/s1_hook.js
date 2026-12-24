import {W,H,C,E,clamp,lerp,prog,el,canvas,footage,CLIPS} from '../engine.js';
export const start=0,end=9.7;
let buf,bx,cv,cx,L={},svg,trace,dim,ticks;
// Masked whole-word line with entrance (word time) and exit (out time).
function line(root,words,{y,size,weight=800,gap=.2,out,align='center',color=C.white}){
  const box=el(root,`left:84px;right:84px;top:${y}px;direction:rtl;text-align:${align};white-space:nowrap;font-size:${size}px;font-weight:${weight};line-height:1.14;letter-spacing:-.022em;color:${color}`);
  const sp=words.map((w,k)=>{const m=document.createElement('span');m.style.cssText=`display:inline-block;overflow:hidden;vertical-align:top;padding:.05em .05em .09em;margin:0 ${k?gap:0}em 0 0`;const i=document.createElement('span');i.style.cssText='display:inline-block';i.textContent=w.s;m.append(i);box.append(m);return i});
  return t=>words.forEach((w,k)=>{const a=E.outQ(prog(t,w.t-.1,w.t+.5)),b=E.inn(prog(t,out+k*.04,out+.32+k*.04));sp[k].style.transform=`translateY(${(1-a)*118-b*118}%)`;sp[k].style.visibility=a>0&&b<1?'visible':'hidden'});
}
export async function init(root){
  buf=document.createElement('canvas');buf.width=W;buf.height=H;bx=buf.getContext('2d');
  [cv,cx]=canvas(root);cx.imageSmoothingQuality='high';
  svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.style.cssText='position:absolute;inset:0;width:100%;height:100%;overflow:hidden';
  const mk=(d,w,c)=>{const p=document.createElementNS(svg.namespaceURI,'path');p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke',c);p.setAttribute('stroke-width',w);p.setAttribute('stroke-linecap','round');p.setAttribute('stroke-linejoin','round');p.setAttribute('pathLength',1);p.setAttribute('vector-effect','none');g.append(p);return p};
  const g=document.createElementNS(svg.namespaceURI,'g');svg.append(g);root.append(svg);svg.g=g;
  trace=mk('M0 0',5,C.red);dim=mk('M0 0',4,'#fff');ticks=[mk('M0 0',4,'#fff'),mk('M0 0',4,'#fff')];
  L.a=line(root,[{t:.6,s:'בוחרים'},{t:1.0,s:'שולחן'}],{y:240,size:152,weight:900,out:3.2});
  L.b=line(root,[{t:1.46,s:'מתכוונן'},{t:2.04,s:'חשמלי'}],{y:414,size:104,weight:400,out:3.26});
  L.c=line(root,[{t:4.22,s:'העיצוב'}],{y:240,size:166,weight:900,out:6.86});
  L.d=line(root,[{t:5.18,s:'הגודל'}],{y:391,size:166,weight:900,out:6.9});
  L.e=line(root,[{t:5.82,s:'והמחיר'}],{y:542,size:166,weight:900,out:6.94});
  L.f=line(root,[{t:7.28,s:'אבל'},{t:7.46,s:'מה'},{t:7.58,s:'לגבי'}],{y:240,size:104,weight:400,out:9.2});
  L.g=line(root,[{t:7.92,s:'המנוע?'}],{y:358,size:190,weight:900,out:9.24});
}
// Source-pixel geometry of the tabletop: [x,y] raised (frame 191) and [x,y] lowered (frame 1); blended by tracked height.
const HT=[[0,302],[19,268],[39,228],[59,186],[79,146],[99,106],[119,68],[139,36],[159,12],[174,3],[190,0]];
const low=f=>{for(let i=1;i<HT.length;i++)if(f<=HT[i][0])return lerp(HT[i-1][1],HT[i][1],(f-HT[i-1][0])/(HT[i][0]-HT[i-1][0]))/302;return 0};
const P={b:[372,602,392,815],l1:[84,643,92,869],lc:[62,647,70,875],l2:[68,660,75,890],f1:[546,834,548,1146],fc:[572,843,576,1156],f2:[606,836,612,1147],r:[842,789,858,1078]};
const paths=h=>{const q=n=>{const [a,b,c,d]=P[n];return [lerp(a,c,h),lerp(b,d,h)]},s=n=>q(n).map(v=>v.toFixed(2)).join(' ');
  const [lx,ly]=q('lc'),[rx,ry]=q('fc'),o=74,a=[lx+2,ly+o],b=[rx-10,ry+o];
  return [`M${s('b')} L${s('l1')} Q${s('lc')} ${s('l2')} L${s('f1')} Q${s('fc')} ${s('f2')} L${s('r')}`,`M${a} L${b}`,`M${a[0]} ${a[1]-24} v48`,`M${b[0]} ${b[1]-24} v48`]};
const LIFT=7.12; // tabletop starts to lift off the frame, exposing the motors in the beam
export async function render(t){
  // Rise 0-4.2, lower again 5.95-LIFT, then twoB reversed (its last frame equals the first of twoRise).
  const k=prog(t,0,4.35),k2=prog(t,5.95,LIFT),up=(CLIPS.twoRise.n-1)/48,s=up*lerp(k,1-Math.pow(1-k,2),.55)*(1-(k2*k2*(3-2*k2)));
  if(t<LIFT)await footage(bx,'twoRise',s);
  else{const q=prog(t,LIFT,8.5);await footage(bx,'twoB',(CLIPS.twoB.n-1)/48*(1-lerp(q*q,q*q*(3-2*q),.6)))}
  // Camera: source focus point mapped to a screen anchor.
  const mv=E.sine(prog(t,7.2,8.75)),push=E.sine(prog(t,7.2,9.75));
  const z=lerp(1.0,1.075,E.sine(prog(t,0,7.4)))*Math.exp(push*1.2+Math.pow(prog(t,8.8,9.7),2)*.35);
  const fx=lerp(540,408,mv),fy=lerp(960,938,mv),ay=lerp(1150,1090,mv);
  const X=clamp(540-fx*z,W-W*z,0),Y=ay-fy*z;
  cx.globalCompositeOperation='source-over';cx.drawImage(buf,X,Y,W*z,H*z);
  if(Y>0){cx.save();cx.translate(0,Y);cx.scale(1,-1);cx.drawImage(buf,X,0,W*z,H*z);cx.restore()} // wall continues above frame
  // Grade
  cx.globalCompositeOperation='multiply';
  const words=E.sine(prog(t,3.7,4.5)),room=E.sine(prog(t,6.85,8.0));
  const d=Math.max(E.sine(prog(t,.1,.9))*.92*(1-E.sine(prog(t,3.2,3.9))*.25),words);
  const g=cx.createLinearGradient(0,0,0,H),v=a=>{const c=x=>Math.round(255*lerp(1,x,a));return `rgb(${c(.28)},${c(.25)},${c(.27)})`};
  g.addColorStop(0,v(d));g.addColorStop(lerp(.22,.34,words),v(d*.98));g.addColorStop(lerp(.31,.42,words),v(d*.62));g.addColorStop(lerp(.42,.5,words),v(d*.14));g.addColorStop(1,v(d*.16));
  cx.fillStyle=g;cx.fillRect(0,0,W,H);
  if(room>0){ // light falls away until only the motor bay is lit
    const f=1-E.sine(prog(t,9.1,9.66)),px=408*z+X,py=938*z+Y;cx.fillStyle=`rgb(${255*f},${255*f},${255*f})`;if(f<1)cx.fillRect(0,0,W,H);
    cx.save();cx.translate(px,py);cx.rotate(.47);cx.scale(1.75,1);const r=lerp(1700,580,room),q=cx.createRadialGradient(0,0,0,0,0,r);
    for(let i=0;i<=10;i++){const x=i/10,l=lerp(1,.03+.97*Math.pow(.5+.5*Math.cos(Math.PI*x),1.25),room);q.addColorStop(x,`rgb(${255*l},${255*l*lerp(1,.95,room)},${255*l*lerp(1,.9,room)})`)}
    cx.fillStyle=q;cx.fillRect(-3000,-3000,6000,6000);cx.restore()}
  cx.globalCompositeOperation='lighten';cx.fillStyle=C.night;cx.fillRect(0,0,W,H);
  // Product line-work, locked to the desk
  svg.g.setAttribute('transform',`translate(${X} ${Y}) scale(${z})`);
  const D=paths(low(s*48));[trace,dim,...ticks].forEach((p,i)=>p.setAttribute('d',D[i]));
  const draw=(p,a,b)=>{p.style.visibility=a-b>.004?'visible':'hidden';p.style.strokeDasharray=`${Math.max(0,a-b)} 2`;p.style.strokeDashoffset=-b};
  draw(trace,E.io(prog(t,4.12,5.0)),E.io(prog(t,4.8,5.5)));
  draw(dim,E.io(prog(t,5.12,5.75)),E.io(prog(t,6.2,6.75)));
  draw(ticks[0],E.out(prog(t,5.08,5.3)),E.out(prog(t,6.2,6.4)));draw(ticks[1],E.out(prog(t,5.6,5.85)),E.out(prog(t,6.55,6.75)));
  const gone=1-E.sine(prog(t,6.42,6.68));[dim,...ticks].forEach(p=>p.style.opacity=gone); // no leftover stub while the desk lowers
  for(const f in L)L[f](t);
}
