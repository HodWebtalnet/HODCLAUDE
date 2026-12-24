import {W,H,C,clamp,lerp,prog,E,kinetic,canvas,el} from '../engine.js';
import {S,kin} from './s5_lib.js';
export const start=57.7,end=62.9;
// KEISAR wordmark redrawn from the showroom sign: geometric heavy capitals, the E is three free red bars.
const PATHS=[['K','M0 0H46V200H0Z M46 84 104 0H164L96 100 164 200H104L46 116Z'],['I','M326 0H372V200H326Z'],['S','M394 0H526V44H440V78H526V200H394V156H480V122H394Z'],['A','M590 0H650L706 200H656L646 160H594L584 200H534Z M604 122H636L620 58Z'],['R','M726 0H874V126H826L876 200H820L770 126V200H726Z M770 44V84H830V44Z']];
let rootEl,cx,g,letters=[],bars=[],f=[],wrap;
export async function init(root){
  rootEl=root;root.style.background=C.paper;[,cx]=canvas(root);
  wrap=el(root,'left:0;top:0;width:1080px;height:1920px;transform-origin:540px 860px;');
  const w=860,sc=w/876,h=200*sc,x=110,y=640;
  const d=el(wrap,`left:0;top:${y}px;width:1080px;height:${h+4}px;overflow:hidden;`);
  const ns='http://www.w3.org/2000/svg',mk=(n,a,p)=>{const e=document.createElementNS(ns,n);for(const k in a)e.setAttribute(k,a[k]);p.append(e);return e};
  const sheet=p=>{const svg=mk('svg',{width:1080,height:h+4,viewBox:`${-x/sc} 0 ${1080/sc} ${(h+4)/sc}`},p);svg.style.cssText='position:absolute;left:0;top:0;overflow:visible';return svg},svg=sheet(d),free=sheet(el(wrap,`left:0;top:${y}px;`)); // letters rise behind a mask, the bars travel freely
  letters=PATHS.map(([n,p])=>mk('path',{d:p,fill:C.ink,'fill-rule':'evenodd'},svg));
  bars=[156,78,0].map(by=>mk('rect',{x:182,y:by,width:124,height:44,fill:C.red},free));
  const L=(w,o)=>f.push(kin(wrap,w,{color:C.ink,...o}));
  L([{t:58.62,s:'ריהוט'},{t:58.94,s:'ארגונומי'}],{weight:400,size:96,y:868});
  L([{t:59.98,s:'הטכנולוגיה'},{t:60.64,s:'שמניעה',br:1},{t:61.3,s:'את'},{t:61.38,s:'סביבת'},{t:61.7,s:'העבודה'},{t:61.92,s:'שלכם'}],{weight:700,size:80,y:1120,lh:1.24,left:60,right:60,dur:.42});
  g=el(wrap,`left:0;right:0;top:1440px;text-align:center;direction:ltr;font-size:47px;font-weight:500;letter-spacing:.01em;color:#45444a;`,'ergonomicoffice.co.il');
}
// soft window light drifting over a paper wall, taken from the rooms in the film
function light(t){
  cx.globalCompositeOperation='source-over';cx.fillStyle=C.paper;cx.fillRect(0,0,W,H);const a=lerp(.55,1,E.sine(prog(t,57.7,59))),m=E.out(prog(t,57.7,62.3))*120;
  cx.save();cx.filter='blur(34px)';cx.translate(m-60,0);cx.transform(1,-.32,-.42,1,520,150);
  cx.fillStyle=`rgba(255,255,255,${.85*a})`;for(let i=0;i<2;i++)for(let j=0;j<3;j++)cx.fillRect(40+i*330,-140+j*560+0,290,500);cx.restore();
  const v=cx.createRadialGradient(540,860,500,540,960,1300);v.addColorStop(0,'rgba(120,96,70,0)');v.addColorStop(1,`rgba(120,96,70,${.17*a})`);cx.fillStyle=v;cx.fillRect(0,0,W,H);
}
export async function render(t){
  // the paper opens from the seam between the two rooms, with the red bars already inside it
  const o=E.io(prog(t,57.72,58.1));rootEl.style.clipPath=o<1?`inset(${960*(1-o)}px 0)`:'';rootEl.style.visibility=o>0?'':'hidden';
  light(t);
  // the three bars of the E rise into place one above the other, like the desk
  bars.forEach((b,i)=>{const p=E.io(prog(t,57.8+i*.03,58.24+i*.03)),q=E.io(prog(t,57.76+i*.02,58.24+i*.02));b.setAttribute('width',lerp(1400,124,p));b.setAttribute('x',lerp(-260,182,p));b.setAttribute('transform',`translate(0 ${lerp(280-.72*(+b.getAttribute('y')),0,q)})`)});
  letters.forEach((l,i)=>{const p=E.outQ(prog(t,58.17+i*.03,58.6+i*.03));l.setAttribute('transform',`translate(0 ${(1-p)*225})`)});
  for(const k of f)k(t);
  g.style.opacity=E.sine(prog(t,59.3,59.8));
  wrap.style.transform=`scale(${lerp(1.035,1,E.out(prog(t,57.7,62.3)))})`;
}
