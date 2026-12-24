import {W,H,C,clamp,lerp,prog,E,rand,kinetic,canvas} from '../engine.js';
import {S,studio,dither,shot,shade,grade,black,leave,kin} from './s5_lib.js';
export const start=29.9,end=43.2;
let rootEl,cx,cv,buf,bx,T=[];
const LY=1180; // resting height of "the line"
export async function init(root){
  rootEl=root;[cv,cx]=canvas(root);buf=document.createElement('canvas');buf.width=W;buf.height=H;bx=buf.getContext('2d');
  const L=(w,o,a,b)=>T.push(leave(kin(root,w,o),a,b));
  const thin={weight:300,size:118},big={weight:800,size:176,lh:1.06};
  L([{t:30.0,s:'ומה'},{t:30.62,s:'זה'},{t:30.8,s:'אומר'}],{...thin,size:124,y:440},31.86,32.12);
  L([{t:31.02,s:'עבורכם?'}],{...big,size:210,y:580},31.9,32.16);
  L([{t:32.16,s:'פעולה'}],{...thin,y:400},33.34,33.58);
  L([{t:32.38,s:'שקטה'},{t:32.78,s:'יותר'}],{...big,y:530},33.38,33.64);
  L([{t:33.74,s:'עלייה'},{t:34.12,s:'וירידה'}],{...thin,weight:500,y:240},36.08,36.32);
  L([{t:34.86,s:'חלקה'},{t:35.24,s:'ומדויקת'}],{...big,size:134,y:372},36.1,36.34);
  L([{t:36.48,s:'צריכת'},{t:36.84,s:'חשמל'}],{...thin,y:300},38.36,38.6);
  L([{t:37.26,s:'נמוכה'},{t:37.7,s:'יותר'}],{...big,y:430},38.38,38.62);
  L([{t:38.76,s:'פחות'}],{...thin,y:230},40.56,40.78);
  L([{t:38.98,s:'התחממות'},{t:39.54,s:'ושחיקה'}],{...big,size:112,y:370,left:50,right:50},40.58,40.8);
  L([{t:40.92,s:'אורך'},{t:41.2,s:'חיים'}],{...thin,y:240},42.82,43.06);
  L([{t:41.5,s:'ארוך'},{t:41.86,s:'יותר'}],{...big,y:370},42.84,43.08);
  L([{t:42.16,s:'למנוע'}],{...thin,y:556},42.86,43.1);
}
const tri=x=>{x-=Math.floor(x);return x<.5?4*x-1:3-4*x};
// B. mechanical noise: many jagged strands that settle into one calm line.
function strands(t){
  const grow=E.sine(prog(t,30.3,32.1)),calm=E.io(prog(t,32.3,33.2));
  const amp=lerp(10,235,grow)*(1-calm)+0;const N=34;
  // morph of the line onto the front edge of the desk top (source px at twoRise frame 0)
  const m=S(t,33.28,33.74);const rz=rise(deskSrc(t));const A=[lerp(-20,EDGE0[0],m),lerp(LY,EDGE0[1]-rz[0],m)],B=[lerp(W+20,EDGE0[2],m),lerp(LY,EDGE0[3]-rz[1],m)];
  const draw=E.outQ(prog(t,30.1,31.2));cx.lineJoin='round';cx.globalCompositeOperation='lighter';
  const one=E.io(prog(calm,.55,1));
  for(let i=0;i<N;i++){const u=i/(N-1)*2-1,own=.35+.65*rand(i+3),ph=rand(i)*9;
    cx.beginPath();for(let k=0;k<=180;k++){const p=k/180,env=Math.pow(Math.sin(Math.PI*clamp(p*.96+.02)),.7);const x=p*9;
      const j=.5*tri(x*1.7+ph+t*1.1)+.32*tri(x*4.3-ph*2-t*1.7)+.18*tri(x*9.1+ph*5+t*2.3);
      const breathe=calm*(1-m)*7*Math.sin(p*7-t*3.2+u*.5)*env;
      const px=lerp(A[0],B[0],(p-.5)*draw+.5),py=lerp(A[1],B[1],(p-.5)*draw+.5)+amp*own*env*j+u*amp*.12*env+breathe;k?cx.lineTo(px,py):cx.moveTo(px,py)}
    const hot=1-calm,al=prog(t,30.1,30.22)*lerp(.34,.075,one)*(1-.35*Math.abs(u));
    cx.strokeStyle=`rgba(${Math.round(lerp(255,226,hot))},${Math.round(lerp(255,190,hot*(.4+.6*rand(i+50))))},${Math.round(lerp(255,165,hot*(.4+.6*rand(i+50))))},${al*(1-S(t,33.8,34.15))})`;
    cx.lineWidth=lerp(2,5,one);cx.stroke()}
  if(one>0){cx.save();cx.shadowColor='rgba(255,255,255,.9)';cx.shadowBlur=36;cx.globalAlpha=one*(1-S(t,33.8,34.15));cx.strokeStyle='#fff';cx.lineWidth=5;cx.lineCap='round';cx.beginPath();for(let k=0;k<=60;k++){const p=k/60;const y=lerp(A[1],B[1],p)+calm*(1-m)*7*Math.sin(p*7-t*3.2)*Math.sin(Math.PI*p),x=lerp(A[0],B[0],p);k?cx.lineTo(x,y):cx.moveTo(x,y)}cx.stroke();cx.restore()}
  cx.globalCompositeOperation='source-over';
}
// Front edge of the desk top in source px [xL,yL,xR,yR] at twoRise second 0, and at the stop position.
const EDGE0=[72,884,560,1150];
const STOP=1.55;
// measured vertical travel of the edge (left / right end) by source frame
const FR=[1,16,31,46,61,76,91,106,121,136,151,166,191],DL=[0,18,41,64,88,112,135,157,178,197,212,223,229],DR=[0,25,56,88,121,154,186,216,245,271,293,308,316];
function rise(s){const f=clamp(s*48+1,1,191);let k=1;while(FR[k]<f)k++;const u=(f-FR[k-1])/(FR[k]-FR[k-1]);return [lerp(DL[k-1],DL[k],u),lerp(DR[k-1],DR[k],u)]}
function deskSrc(t){ // up on "עלייה", down on "וירידה", settles exactly on the mark at "מדויקת"
  if(t<34.62)return 3.75*E.sine(prog(t,33.72,34.62));
  return lerp(3.75,STOP,E.io(prog(t,34.62,35.72)))}
async function desk(t){
  const z=lerp(1,1.05,prog(t,33.7,36.5)),s=deskSrc(t);const v=await shot(cx,'twoRise',s,{z,fx:420,fy:1100,sx:420,sy:1100});
  grade(cx,.8,520,1000);shade(cx,1920,.5,1300,0);
  // the mark grows along the real front edge as the top arrives, and locks with one soft pulse
  const on=E.io(prog(t,35.3,35.8)),hit=prog(t,35.72,36.2);if(on>0){const X=x=>v.x+x*z,Y=y=>v.y+y*z,rz=rise(s),[a,b0,c,d0]=EDGE0,b=b0-rz[0],d=d0-rz[1],sl=(d-b)/(c-a);
    const r=lerp(a,c,on);cx.save();cx.lineCap='round';cx.strokeStyle=C.red;cx.lineWidth=6;cx.shadowColor='rgba(227,24,45,.8)';cx.shadowBlur=8+30*Math.sin(Math.PI*hit);cx.beginPath();cx.moveTo(X(a),Y(b));cx.lineTo(X(r),Y(b+(r-a)*sl));cx.stroke();cx.restore()}
}
function studioGlow(k){if(k<=0)return;cx.save();cx.globalCompositeOperation='lighter';const g=cx.createRadialGradient(560,1500,0,560,1500,900);g.addColorStop(0,`rgba(31,32,41,${.5*k})`);g.addColorStop(1,'rgba(0,0,0,0)');cx.fillStyle=g;cx.fillRect(0,0,W,H);cx.restore()}
// C. power drawn, as a field of light rods.
function rods(t){
  const N=72,gap=W/N;const sink=E.inn(prog(t,38.5,39.0)); // drawn over whatever is behind
  cx.save();cx.globalCompositeOperation='lighter';
  for(let i=0;i<N;i++){const p=i/(N-1),d=(1-p)*.5;const up=E.outQ(prog(t,36.34+.2*Math.abs(p-.5)*2,37.14+.18*Math.abs(p-.5)*2));
    const n=.5+.5*Math.sin(p*11+t*2.1)*Math.sin(p*4.3-t*1.3),n2=.5+.5*Math.sin(i*2.4+t*3);
    const hi=900+190*n+46*n2,lo=128+16*Math.sin(p*6-t*2.4);const dn=E.io(prog(t,37.16+d,37.86+d));
    const h=lerp(hi,lo,dn)*up,x=(i+.5)*gap,y=H-250*(dn)-0; // the calm level sits inside the safe picture area
    const base=H,top=base-(h+lerp(0,430,dn))*(1-.8*sink);if(h<2)continue;
    const g=cx.createLinearGradient(0,top,0,base);const a=lerp(1,.85,dn)*(1-sink)*prog(t,36.34,36.5);
    g.addColorStop(0,`rgba(255,150,120,${a})`);g.addColorStop(.02,`rgba(240,44,58,${a})`);g.addColorStop(lerp(.4,.24,dn),`rgba(190,16,36,${.75*a})`);g.addColorStop(1,`rgba(120,8,22,${lerp(.35,0,dn)})`);
    cx.fillStyle=g;cx.beginPath();cx.roundRect(x-2.6,top,5.2,base-top,2.6);cx.fill();
    const q=cx.createRadialGradient(x,top+4,0,x,top+4,34);q.addColorStop(0,`rgba(255,70,60,${.30*up*(1-sink)})`);q.addColorStop(1,'rgba(255,40,40,0)');cx.fillStyle=q;cx.fillRect(x-34,top-30,68,68)}
  cx.restore()}
// D. real motor: heat drains out of the metal, scuffs clear.
const RAMP=(()=>{const st=[[0,6,5,9],[.12,44,6,12],[.32,168,22,20],[.55,238,92,28],[.78,255,184,84],[1,255,244,214]],o=[];for(let i=0;i<256;i++){const v=i/255;let k=1;while(st[k][0]<v)k++;const a=st[k-1],b=st[k],u=(v-a[0])/(b[0]-a[0]);o.push([1,2,3].map(j=>lerp(a[j],b[j],u)))}return o})();
const Z0=1.62;let mv,ANCH=[312,1170];
async function motor(t){
  const z=lerp(Z0,Z0*1.05,prog(t,38.6,41)),s=lerp(5.9,6.9,prog(t,38.6,41.2));
  mv=await shot(cx,'bldc',s,{z,fx:455,fy:1010,sx:520,sy:1190});
  // measured on the source: the dolly moves the flange, so the marks and the spiral follow it
  const q=(s*30+1-178)/32;ANCH=[lerp(338,306,q),lerp(1130,1180,q)];
  const wear=1-S(t,39.62,40.5);if(wear>0){cx.save();cx.translate(mv.x+lerp(457,452,q)*z,mv.y+lerp(1053,1095,q)*z);cx.rotate(-.2);cx.globalCompositeOperation='soft-light';
    for(let i=0;i<60;i++){const r=lerp(.66,.93,rand(i)),a=5.1+rand(i+170)*3.9,l=.12+.5*rand(i+240),gone=clamp(wear*1.6-rand(i+9)*.6),rx=112*z*r,ry=lerp(131,146,q)*z*r;
      cx.lineWidth=1.2+1.4*rand(i+31);for(const [o,c] of [[0,`rgba(0,0,0,${.62*gone})`],[1.5,`rgba(255,255,255,${.45*gone})`]]){cx.strokeStyle=c;cx.beginPath();cx.ellipse(o,o,rx,ry,0,a,a+l);cx.stroke()}}cx.restore()}
  const cool=prog(t,38.95,40.25);if(cool<1){const im=cx.getImageData(0,500,W,1420),d=im.data;const front=lerp(-500,1500,E.sine(cool));
    for(let y=0,i=0;y<1420;y++)for(let x=0,ry=Math.min(1,y/200);x<W;x++,i+=4){const q=(W-x)*.8+(y*.35);let k=(q-front)/420;k=k<0?0:k>1?1:k;if(k===0)continue;k=k*k*(3-2*k);const v=Math.min(255,(d[i]*.3+d[i+1]*.59+d[i+2]*.11)*1.12)|0,c=RAMP[v];let lo=(v-44)/70;lo=lo<0?0:lo>1?1:lo;k*=lo*ry;if(k===0)continue;d[i]+=(c[0]-d[i])*k;d[i+1]+=(c[1]-d[i+1])*k;d[i+2]+=(c[2]-d[i+2])*k}
    cx.putImageData(im,0,500)}
  shade(cx,0,.92,820,0,'7,7,12');shade(cx,1920,.6,1500,0,'7,7,12');
}
// E. every turn of the shaft leaves a ring, and it simply keeps going.
function rings(t){
  const a=prog(t,40.66,40.9);const op=S(t,41.06,41.72);const z=mv?.z||1.7,x0=(mv?.x||0)+ANCH[0]*z,y0=(mv?.y||0)+ANCH[1]*z;
  const fly=E.inn(prog(t,42.6,43.15)),X=lerp(x0,540,op),Y=lerp(y0,1190,op),sc=lerp(1,3.4,fly);
  const turns=Math.max(0,(t-40.62)*4.6)*(1+.25*prog(t,41.5,43)),pitch=52;const head=turns*2*Math.PI;
  cx.save();cx.translate(X,Y);cx.rotate(lerp(-.25,0,op));cx.scale(sc*lerp(.34,1,op),sc*lerp(.44,1,op));cx.globalCompositeOperation='lighter';cx.lineCap='butt';
  const R=th=>10+pitch*th/(2*Math.PI);const st=.06;const seg=.5;const fade=1-prog(t,42.85,43.12);
  for(let th=0;th<head;th+=seg){const age=(head-th)/(2*Math.PI);const al=(.3+.7*Math.exp(-age*1.2))*a*fade;const h=Math.exp(-age*7);
    cx.strokeStyle=`rgba(255,${Math.round(lerp(250,96,h))},${Math.round(lerp(248,84,h))},${al})`;cx.lineWidth=lerp(3,9,Math.exp(-age*4))/Math.sqrt(sc);
    cx.beginPath();const e=Math.min(head,th+seg+.002);for(let q=th;q<e+st;q+=st){const v=Math.min(q,e),r=R(v);const c=Math.cos(-v),s=Math.sin(-v);q===th?cx.moveTo(r*c,r*s):cx.lineTo(r*c,r*s)}cx.stroke()}
  const r=R(head),hx=r*Math.cos(-head),hy=r*Math.sin(-head);const g=cx.createRadialGradient(hx,hy,0,hx,hy,70);g.addColorStop(0,`rgba(255,120,100,${a*fade})`);g.addColorStop(.1,`rgba(240,50,60,${.75*a*fade})`);g.addColorStop(.3,`rgba(227,24,45,${.22*a*fade})`);g.addColorStop(1,'rgba(227,24,45,0)');cx.fillStyle=g;cx.fillRect(hx-70,hy-70,140,140);cx.restore();
}
export async function render(t){
  rootEl.style.opacity=prog(t,29.88,30.0);
  cx.globalAlpha=1;cx.globalCompositeOperation='source-over';
  if(t<34.2){
    studio(cx,{y:LY-80,k:lerp(.55,.8,Math.sin((t-30)*.9)*.5+.5)});
    if(t>33.4){const main=cx;cx=bx;await desk(t);cx=main;cx.save();cx.globalAlpha=S(t,33.42,33.95);cx.drawImage(buf,0,0);cx.restore()}
    else dither(cx);
    strands(t);
  }else if(t<36.6){await desk(t);black(cx,S(t,36.12,36.56))}
  else if(t<39.1){const k=1-S(t,38.62,39.1);cx.fillStyle=`rgb(${7*k},${7*k},${12*k})`;cx.fillRect(0,0,W,H)}
  if(t>=36.3&&t<39.05){studioGlow(S(t,36.3,37)*(1-S(t,37.2,38.2)));rods(t);dither(cx)}
  if(t>=38.62&&t<41.2){const main=cx;cx=bx;await motor(t);cx=main;cx.save();cx.globalAlpha=S(t,38.62,39.1);cx.globalCompositeOperation=t<39.1?'lighter':'source-over';cx.drawImage(buf,0,0);cx.restore();black(cx,S(t,40.6,41.12))}
  if(t>=40.6){if(t>=41.12)studio(cx,{y:1190,k:.75*S(t,41.12,42)*(1-prog(t,42.7,43.1))});rings(t);const v=.94*S(t,41.12,41.7);shade(cx,680,v,900,0,'7,7,12');cx.fillStyle=`rgba(7,7,12,${v})`;cx.fillRect(0,0,W,680);dither(cx)}
  for(const f of T)f(t);
}
