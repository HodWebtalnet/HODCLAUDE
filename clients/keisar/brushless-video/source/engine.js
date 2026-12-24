// Shared engine. Every frame is a pure function of t (seconds): no Date.now, no Math.random, no CSS transitions/animations.
export const W=1080,H=1920,DUR=62.8;
export const C={ink:'#0b0b0f',night:'#07070c',night2:'#14141c',paper:'#f4f1ec',white:'#ffffff',red:'#e3182d',redDeep:'#a80f20',copper:'#d98545',steel:'#b9bec7',mute:'#9a9ca6'};
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,k)=>a+(b-a)*k;
export const prog=(t,a,b)=>clamp((t-a)/(b-a));
export const E={out:x=>1-Math.pow(1-x,3),outQ:x=>1-Math.pow(1-x,5),inn:x=>x*x*x,io:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,sine:x=>.5-.5*Math.cos(Math.PI*x),back:x=>1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2)};
export const rand=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)}; // deterministic
export function el(parent,css='',html='',tag='div'){const d=document.createElement(tag);d.style.cssText='position:absolute;'+css;if(html)d.innerHTML=html;parent.append(d);return d}
// Kinetic Hebrew line. words:[{t:startTime,s:'text',c?:color}] -> returns update(t). Whole words only (never per-letter; RTL safe). Masked rise.
export function kinetic(parent,words,{size=92,weight=800,color=C.white,y=300,align='center',lh=1.12,right=90,left=90,dur=.45}={}){
  const box=el(parent,`left:${left}px;right:${right}px;top:${y}px;direction:rtl;text-align:${align};font-size:${size}px;font-weight:${weight};line-height:${lh};color:${color};letter-spacing:-.015em;`);
  const sp=words.map(w=>{const m=document.createElement('span');m.style.cssText='display:inline-block;overflow:hidden;vertical-align:top;padding:.04em .04em .1em;margin:0 0 -.08em .2em';const i=document.createElement('span');i.style.cssText='display:inline-block;will-change:transform;'+(w.c?`color:${w.c};`:'');i.textContent=w.s;m.append(i);box.append(m);if(w.br)box.append(document.createElement('br'));return i});
  const f=t=>words.forEach((w,k)=>{const p=E.outQ(prog(t,w.t-.08,w.t-.08+dur));sp[k].style.transform=`translateY(${(1-p)*115}%)`;sp[k].style.opacity=p>0?1:0});f.box=box;return f}
const cache=new Map();
// Footage: draws clip `name` at source second s (clamped) to a 1080x1920 2d context. Await it.
export const CLIPS={bldc:{fps:30},oneA:{fps:48},oneB:{fps:48},oneRise:{fps:48},twoA:{fps:48},twoB:{fps:48},twoRise:{fps:48}};
export async function footage(cx,name,s,{x=0,y=0,w=W,h=H}={}){const c=CLIPS[name];const n=clamp(Math.round(s*c.fps),0,c.n-1)+1;const u=`footage/${name}/${String(n).padStart(4,'0')}.jpg`;let im=cache.get(u);if(!im){im=new Image();im.src=u;await im.decode();cache.set(u,im);if(cache.size>40)cache.delete(cache.keys().next().value)}cx.drawImage(im,x,y,w,h)}
export function canvas(parent,css=''){const c=el(parent,'left:0;top:0;'+css,'','canvas');c.width=W;c.height=H;return [c,c.getContext('2d')]}
