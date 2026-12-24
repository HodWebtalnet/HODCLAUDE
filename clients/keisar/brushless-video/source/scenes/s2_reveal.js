import {W,H,C,E,lerp,prog,el,canvas,footage} from '../engine.js';
export const start=9.6,end=14.5;
let buf,bx,cx,L=[];
function line(root,words,{y,size,weight=800,out,gap=.2}){
  const box=el(root,`left:60px;right:60px;top:${y}px;direction:rtl;text-align:center;white-space:nowrap;font-size:${size}px;font-weight:${weight};line-height:1.14;letter-spacing:-.022em;color:${C.white}`);
  const sp=words.map((w,k)=>{const m=document.createElement('span');m.style.cssText=`display:inline-block;overflow:hidden;vertical-align:top;padding:.05em .05em .09em;margin:0 ${k?gap:0}em 0 0`;const i=document.createElement('span');i.style.cssText='display:inline-block;'+(w.w?`font-weight:${w.w}`:'');i.textContent=w.s;m.append(i);box.append(m);return i});
  L.push(t=>words.forEach((w,k)=>{const a=E.outQ(prog(t,w.t-.1,w.t+.55)),b=E.inn(prog(t,out+k*.03,out+.26+k*.03));sp[k].style.transform=`translateY(${(1-a)*118-b*118}%)`;sp[k].style.visibility=a>0&&b<1?'visible':'hidden'}));
}
// Monotone cubic time-remap: film time -> source seconds. Exploded view breathes, assembly lands on 12.55, then slow orbit.
const K=[[9.6,0,.55],[10.35,.5,1.0],[11.4,2.45,2.3],[12.55,4.72,1.35],[14.5,6.93,1.0]];
function remap(t){for(let i=0;i<K.length-1;i++){const [a,p,m]=K[i],[b,q,n]=K[i+1];if(t<=b){const h=b-a,x=Math.max(0,(t-a)/h),x2=x*x,x3=x2*x;return (2*x3-3*x2+1)*p+(x3-2*x2+x)*h*m+(-2*x3+3*x2)*q+(x3-x2)*h*n}}return 6.93}
export async function init(root){
  buf=document.createElement('canvas');buf.width=W;buf.height=H;bx=buf.getContext('2d');
  [,cx]=canvas(root);cx.imageSmoothingQuality='high';
  line(root,[{t:10.1,s:'תכירו'},{t:10.46,s:'את'},{t:10.56,s:'טכנולוגיית'}],{y:240,size:104,weight:400,out:13.96});
  line(root,[{t:11.18,s:'הברשלס'}],{y:358,size:190,weight:900,out:14.0});
  line(root,[{t:12.18,s:'מנוע'},{t:12.5,s:'חשמלי'},{t:13.02,s:'ללא',w:800},{t:13.3,s:'מברשות',w:800}],{y:578,size:84,weight:400,out:14.03});
}
export async function render(t){
  await footage(bx,'bldc',remap(t));
  const z=lerp(1.12,1.0,E.out(prog(t,9.6,12.4)))*lerp(1,1.035,prog(t,12.2,14.5)),X=(W-W*z)/2,Y=lerp(-40,120,E.sine(prog(t,9.7,11.3)))+(H-H*z)*.55;
  cx.globalCompositeOperation='source-over';cx.drawImage(buf,X,Y,W*z,H*z);
  if(Y>0){cx.save();cx.translate(0,Y);cx.scale(1,-1);cx.drawImage(buf,X,0,W*z,H*z);cx.restore()}
  const l=E.sine(prog(t,9.55,10.15))*lerp(1,.12,E.sine(prog(t,14.05,14.48)));
  cx.globalCompositeOperation='multiply';cx.fillStyle=`rgb(${255*l},${255*l},${255*l})`;cx.fillRect(0,0,W,H);
  const g=cx.createLinearGradient(0,0,0,900);g.addColorStop(0,'#9a9aa4');g.addColorStop(.6,'#b4b4bc');g.addColorStop(1,'#fff');cx.fillStyle=g;cx.fillRect(0,0,W,900);
  cx.globalCompositeOperation='lighten';cx.fillStyle=C.night;cx.fillRect(0,0,W,H);
  for(const f of L)f(t);
}
