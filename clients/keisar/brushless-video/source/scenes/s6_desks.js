import {W,H,C,clamp,lerp,prog,E,canvas} from '../engine.js';
import {S,studio,dither,shot,shade,grade,black,leave,kin} from './s5_lib.js';
export const start=43.1,end=58.15;
let cx,T=[],top,topx,cut;
const mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return [c,c.getContext('2d')]};
// Outline of the finished motor in the last bldc frame (source px), so it can leave its studio as a solid object.
const HOLD=6.95,MOTOR=[[279,876],[288,866],[320,858],[404,860],[650,702],[728,658],[800,648],[874,663],[942,707],[965,752],[1009,815],[1022,890],[1002,981],[929,1050],[646,1232],[640,1306],[616,1323],[544,1298],[368,1230],[355,1198],[318,1215],[288,1203],[278,1169],[308,1134],[322,1118]];
export async function init(root){
  [,cx]=canvas(root);[top,topx]=mk();
  let m,mx;[m,mx]=mk();mx.filter='blur(1.6px)';mx.beginPath();MOTOR.forEach(([x,y],i)=>i?mx.lineTo(x,y):mx.moveTo(x,y));mx.fill();
  let c2;[cut,c2]=mk();await shot(c2,'bldc',HOLD,{});c2.globalCompositeOperation='destination-in';c2.drawImage(m,0,0);
  const L=(w,o,a,b)=>T.push(leave(kin(root,w,o),a,b));
  const thin={weight:300,size:118},big={weight:800,size:176,lh:1.06},room={weight:500,size:112};
  L([{t:43.46,s:'בקיסר'},{t:43.9,s:'ריהוט'},{t:44.18,s:'ארגונומי'}],{weight:400,size:56,y:226},46.8,47.04);
  L([{t:45.36,s:'טכנולוגיית'}],{...thin,size:110,y:312},46.82,47.06);
  L([{t:45.96,s:'הברשלס'}],{...big,size:160,y:424},46.84,47.08);
  L([{t:47.18,s:'בשולחנות'}],{...room,y:240},48.62,48.86);
  L([{t:47.3,s:'המתכווננים'}],{...big,size:156,y:368},48.66,48.9);
  L([{t:49.1,s:'דגמים'}],{...room,y:240},50.42,50.64);
  L([{t:49.5,s:'חד־מנועיים'}],{...big,size:160,y:366},50.44,50.66);
  L([{t:50.86,s:'דגמים'}],{...room,y:240},52.22,52.44);
  L([{t:51.26,s:'דו־מנועיים'}],{...big,size:160,y:366},52.24,52.46);
  L([{t:53.5,s:'חוויית'},{t:54.02,s:'עבודה'}],{weight:300,size:96,y:756},56.04,56.26);
  L([{t:54.34,s:'שקטה,'},{t:55.16,s:'חלקה'},{t:55.72,s:'ואמינה'}],{weight:800,size:100,y:884,left:50,right:50},56.06,56.28);
  L([{t:56.4,s:'יום'},{t:56.8,s:'אחרי'},{t:57.08,s:'יום'}],{weight:800,size:160,y:866},57.56,57.74);
}
// the finished motor on black, then it lifts out of the studio and lands on a real motor in the crossbeam
const SPOT=[564,1006];
async function motorIn(t){
  const s=lerp(4.6,HOLD,E.sine(prog(t,43.1,46.6))),z0=lerp(1.12,1,E.sine(prog(t,43.1,46.72)));
  const p=E.io(prog(t,46.7,47.34)),lit=E.sine(prog(t,46.66,47.4));
  const studioShot=()=>shot(cx,'bldc',s,{z:z0,fx:600,fy:960,sx:560,sy:1150});
  if(t<46.66){await studioShot();shade(cx,0,.7,760,0,'7,7,12');black(cx,1-E.out(prog(t,43.08,43.85)));return}
  // one continuous build: motors exposed, frame closes (twoA), table top lands (twoB)
  const u=prog(t,47.42,47.96),q=.95+4*u*(.35+.65*u)+(t>47.96?2.3*E.sine(.1+.9*prog(t,47.96,48.8)):0),z=lerp(1.95,1.06,E.io(prog(t,47.2,48.9)));const cam={z,fx:lerp(SPOT[0],470,E.io(prog(t,47.2,48.9))),fy:1003,sx:lerp(560,500,prog(t,47.2,48.9)),sy:1120};
  const v=await(q<4.95?shot(cx,'twoA',q,cam):shot(cx,'twoB',q-4.95+.3,cam));
  grade(cx,.84);shade(cx,1920,.5,1300,0);black(cx,1-lit);
  const gone=S(t,46.66,46.9);if(gone<1){const m=cx;m.save();m.globalAlpha=1-gone;await studioShot();m.restore()}
  const a=1-S(t,47.34,47.43);if(a>0){const ax=668,ay=985,x0=clamp(560-600*z0,W-W*z0,0)+ax*z0,y0=clamp(1150-960*z0,H-H*z0,0)+ay*z0,k=lerp(z0,.181*v.z,p);
    cx.save();cx.globalAlpha=a;cx.translate(lerp(x0,v.x+SPOT[0]*v.z,p),lerp(y0,v.y+SPOT[1]*v.z,p)-90*Math.sin(Math.PI*p));cx.rotate(p*1.04);cx.scale(k,k);cx.imageSmoothingQuality='high';cx.drawImage(cut,-ax,-ay);cx.restore()}
}
async function one(t){const p=E.sine(prog(t,48.9,50.7)),z=lerp(1.85,1.4,p);
  await shot(cx,'oneA',lerp(2.75,4.7,prog(t,48.9,50.25)),{z,fx:lerp(790,650,p),fy:1000,sx:lerp(560,600,p),sy:lerp(1080,1010,p)});grade(cx,.8,560,1020);shade(cx,1920,.45,1350,0)}
async function two(t){const p=E.sine(prog(t,50.68,52.9)),z=lerp(2.0,1.45,p);
  await shot(cx,'twoA',lerp(.55,1.95,prog(t,50.68,52.9)),{z,fx:lerp(500,520,p),fy:985,sx:540,sy:1120});grade(cx,.84);shade(cx,1920,.45,1350,0)}
const SEAM=960;
async function split(t){
  // two finished desks close over the open frame from above and below, one move
  const p=E.io(prog(t,52.46,53.16)),src=lerp(0,3.9,E.sine(prog(t,53.1,57.1))),z=lerp(1.08,1.13,prog(t,52.42,58)),off=SEAM*(1-p);
  if(p<1)await two(t);
  await shot(topx,'twoRise',src,{z,fx:480,fy:1010,sx:500,sy:1050});
  cx.save();cx.beginPath();cx.rect(0,SEAM+off,W,SEAM);cx.clip();cx.drawImage(top,0,540+off);cx.restore();
  await shot(topx,'oneRise',src,{z,fx:500,fy:1000,sx:500,sy:1000});
  cx.save();cx.beginPath();cx.rect(0,-off,W,SEAM);cx.clip();cx.drawImage(top,0,-560-off);cx.restore();
  // dark band across the seam carries the words
  const b=S(t,53.05,53.55);if(b>0){const g=cx.createLinearGradient(0,470,0,1360);[[0,0],[.16,.2],[.32,.78],[.5,.88],[.64,.78],[.84,.2],[1,0]].forEach(([o,a])=>g.addColorStop(o,`rgba(9,8,12,${a*b})`));cx.fillStyle=g;cx.fillRect(0,470,W,890)}
  // day after day: the light goes from afternoon to evening and back to morning
  const d=prog(t,56.15,57.75);if(d>0&&d<1){const eve=Math.sin(Math.PI*clamp(d*1.6)),nite=Math.pow(Math.sin(Math.PI*clamp((d-.12)/.8)),2);
    cx.save();cx.globalCompositeOperation='multiply';cx.fillStyle=`rgba(255,150,84,${.5*Math.max(0,eve)})`;cx.fillRect(0,0,W,H);cx.fillStyle=`rgba(34,44,84,${.78*nite})`;cx.fillRect(0,0,W,H);cx.restore()}
}
export async function render(t){
  cx.globalAlpha=1;cx.globalCompositeOperation='source-over';
  if(t<48.9)await motorIn(t);
  else if(t<50.68)await one(t);
  else if(t<52.46)await two(t);
  else await split(t);
  if(t<46.66)dither(cx,.025);
  for(const f of T)f(t);
}
