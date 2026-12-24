// Shared helpers for s5/s6/s7 (same owner).
import {W,H,C,clamp,lerp,prog,E,rand,el,footage,canvas,kinetic} from '../engine.js';
export const S=(t,a,b)=>E.io(prog(t,a,b));
let grain;
function grainTile(){if(grain)return grain;const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),d=x.createImageData(256,256);for(let i=0;i<65536;i++){const v=rand(i)*255;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v;d.data[i*4+3]=255}x.putImageData(d,0,0);return grain=c}
// Dither so dark gradients survive video compression.
export function dither(cx,a=.035){cx.save();cx.globalCompositeOperation='overlay';cx.globalAlpha=a*2.4;cx.fillStyle=cx.createPattern(grainTile(),'repeat');cx.fillRect(0,0,W,H);cx.restore()}
// Night studio: same cool back glow as the bldc footage.
export function studio(cx,{y=700,k=1,x=560,r=900}={}){cx.fillStyle=C.night;cx.fillRect(0,0,W,H);const g=cx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(62,64,82,${.62*k})`);g.addColorStop(.45,`rgba(36,37,50,${.42*k})`);g.addColorStop(1,'rgba(7,7,12,0)');cx.fillStyle=g;cx.fillRect(0,0,W,H)}
// Footage with a virtual camera: source point (fx,fy) is held at screen (sx,sy) at zoom z, clamped so the frame stays full.
export async function shot(cx,name,s,{z=1,fx=540,fy=960,sx=540,sy=960}={}){const w=W*z,h=H*z;const x=clamp(sx-fx*z,W-w,0),y=clamp(sy-fy*z,H-h,0);cx.imageSmoothingQuality='high';await footage(cx,name,s,{x,y,w,h});return {x,y,z}}
export function shade(cx,y0,a0,y1,a1,rgb='9,8,12'){const g=cx.createLinearGradient(0,y0,0,y1);for(let i=0;i<=8;i++){const k=i/8;g.addColorStop(k,`rgba(${rgb},${lerp(a0,a1,E.sine(k))})`)}cx.fillStyle=g;cx.fillRect(0,Math.min(y0,y1),W,Math.abs(y1-y0))}
// Title grade: full strength behind the type (0..y0), then eases out by y1.
export function grade(cx,a,y0=540,y1=1000){if(a<=0)return;cx.fillStyle=`rgba(9,8,12,${a})`;cx.fillRect(0,0,W,y0);shade(cx,y0,a,y1,0)}
export function black(cx,a){if(a<=0)return;cx.fillStyle=`rgba(7,7,12,${a})`;cx.fillRect(0,0,W,H)}
// Text block with an exit: lifts and fades between a and b.
// kinetic() leaves a trailing word gap on the left; shift the box by half of it so centred lines are truly centred.
export const kin=(p,w,o)=>{const s=(o.size||92)*.1;return kinetic(p,w,{...o,left:(o.left??90)-s,right:(o.right??90)+s})};
export const leave=(f,a,b,dy=-40)=>t=>{f(t);const p=E.inn(prog(t,a,b));f.box.style.opacity=1-p;f.box.style.transform=`translateY(${p*dy}px)`;f.box.style.visibility=t>=b?'hidden':''};
