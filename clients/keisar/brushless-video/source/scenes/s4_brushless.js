import {C,E,clamp,lerp,prog,rand,el,kinetic} from '../engine.js';
import {T,D,studio,camPath,mat,mesh,lathe,sector,tube,shaft,ghostMat,edgeRods,turned,speck,FACE,mergeGeometries,RoundedBoxGeometry} from './motor3d.js';
export const start=23.9,end=30.0;
// 12-slot / 8-pole BLDC, concentrated windings, phase order A,B,C ccw. 4 pole pairs: electrical angle = 4 x mechanical.
const Y0=1.36,YAW=-24*D,NS=12,FZ=.75;
let S,cam,G,M,rotor,U,flux,ghosts=[],boardDim={value:1},txt,pcbU,ledU;
const ON=25.55;
const theta=t=>{const x=Math.max(0,t-ON),r=1.3,w=2*Math.PI*.56;return 7*D+(x<r?w*x*x/(2*r):w*(x-r/2))};
// current in the coil on the tooth at angle a: field leads the rotor by 90 electrical degrees (max torque, ccw)
const cur=(a,th)=>Math.cos(4*(a-th)-Math.PI/2);

function stator(p){
  const Ro=1.3,Ry=1.12,Rt=.665,tw=.105,s=new T.Shape();for(let i=0;i<=144;i++){const a=i/144*2*Math.PI;i?s.lineTo(Ro*Math.cos(a),Ro*Math.sin(a)):s.moveTo(Ro,0)};const h=new T.Path();const half=Math.PI/NS-.045;
  for(let i=0;i<NS;i++){const a=i*2*Math.PI/NS;const pt=(r,w)=>[r*Math.cos(a)-w*Math.sin(a),r*Math.sin(a)+w*Math.cos(a)];
    const f=pt(Ry-.03,-tw-.03);if(i==0)h.moveTo(...pt(Ry,-tw-.06));h.lineTo(...pt(Ry,-tw-.06));h.lineTo(...f);h.lineTo(...pt(Ry-.06,-tw));h.lineTo(...pt(Rt+.085,-tw));
    h.lineTo((Rt+.045)*Math.cos(a-half),(Rt+.045)*Math.sin(a-half));h.lineTo(Rt*Math.cos(a-half),Rt*Math.sin(a-half));h.absarc(0,0,Rt,a-half,a+half,false);h.lineTo((Rt+.045)*Math.cos(a+half),(Rt+.045)*Math.sin(a+half));
    h.lineTo(...pt(Rt+.085,tw));h.lineTo(...pt(Ry-.06,tw));h.lineTo(...pt(Ry-.03,tw+.03));h.lineTo(...pt(Ry,tw+.06));
    const a1=a+Math.asin((tw+.06)/Ry),a2=a+2*Math.PI/NS-Math.asin((tw+.06)/Ry);h.absarc(0,0,Ry,a1,a2,false)}
  s.holes.push(h);for(let i=0;i<4;i++){const a=(45+90*i)*D,q=new T.Path();q.absarc(1.215*Math.cos(a),1.215*Math.sin(a),.034,0,2*Math.PI,true);s.holes.push(q)}
  const g=new T.ExtrudeGeometry(s,{depth:.036,bevelEnabled:true,bevelThickness:.006,bevelSize:.005,bevelSegments:1,curveSegments:10});
  const st=mat({color:'#9297a0',metalness:.95,roughness:.34},{u:{uC:U.cur},pars:'uniform vec3 uC;',rough:speck,
    emis:'{float a=atan(vL.y,vL.x)*6./3.14159265;float k=floor(a+.5);float ph=mod(k+12.,3.);float c=ph<.5?uC.x:ph<1.5?uC.y:uC.z;float r=length(vL.xy);float tip=smoothstep(.86,.67,r)*smoothstep(.5,.3,abs(a-k));totalEmissiveRadiance+=mix(vec3(.08,.22,.48),vec3(.36,.60,1.15),step(0.,c))*abs(c)*tip*.7;}'});
  const n=22,im=new T.InstancedMesh(g,st,n),m=new T.Matrix4();for(let i=0;i<n;i++)im.setMatrixAt(i,m.makeTranslation(0,0,-.5+i*.0465));im.castShadow=im.receiveShadow=true;im.frustumCulled=false;p.add(im);
  for(let i=0;i<4;i++){const a=(45+90*i)*D,b=mesh(new T.CylinderGeometry(.052,.052,.05,6),mat({color:'#cfd2d8',metalness:1,roughness:.22}),p);b.rotation.x=Math.PI/2;b.position.set(1.215*Math.cos(a),1.215*Math.sin(a),.545);
    const w=mesh(lathe([[.03,0],[.075,0],[.075,.016],[.03,.016]],32),mat({color:'#b9bdc6',metalness:1,roughness:.3}),p);w.position.set(b.position.x,b.position.y,.523)}
  // coils: real turns, 2 layers, wound on a dark insulator
  const turns=[],hz=.5;const loop=(r,o)=>{const w=tw+.025+o,z=hz+.045+o,pts=[],c=.075+o*.8;const cr=[[w-c,z-c,0],[-(w-c),z-c,90],[-(w-c),-(z-c),180],[w-c,-(z-c),270]];for(const [x,zz,d] of cr)for(let k=0;k<=4;k++){const a=(d+k*22.5)*D;pts.push(new T.Vector3(r,x+c*Math.cos(a),zz+c*Math.sin(a)))}return new T.TubeGeometry(new T.CatmullRomCurve3(pts,true,'chordal'),56,.0205,7,true)};
  for(let k=0;k<8;k++)turns.push(loop(.765+k*.041,.022));for(let k=0;k<6;k++)turns.push(loop(.826+k*.041,.057));for(let k=0;k<4;k++)turns.push(loop(.908+k*.041,.092));
  const cg=mergeGeometries(turns),ins=new RoundedBoxGeometry(.40,2*tw+.045,2*hz+.1,3,.04);ins.translate(.925,0,0);
  const flA=sector(.733,.752,-13.2*D,13.2*D,-hz-.13,hz+.13,.004,8),im2=mat({color:'#141418',roughness:.55,metalness:.05,envMapIntensity:.7});
  for(let i=0;i<NS;i++){const a=i*30*D,q=new T.Group();q.rotation.z=a;p.add(q);
    const cu=mat({color:'#c8652e',metalness:1,roughness:.26},{u:{uI:U.coil[i%3]},pars:'uniform float uI;',color:'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.42,.38,.38),.5*smoothstep(0.,.75,abs(uI)));',rough:speck,emis:'{float p=max(uI,0.),n=max(-uI,0.);totalEmissiveRadiance+=(vec3(.30,.56,1.10)*(p*p*.62+p*.08)+vec3(.035,.15,.34)*(n*n*.78+n*.08))*'+FACE+';}'});
    mesh(cg,cu,q);mesh(ins,im2,q);mesh(flA,im2,q)}
}
function buildRotor(p){const g=new T.Group();p.add(g);
  mesh(lathe([[.15,-.52],[.49,-.52],[.505,-.505],[.505,.505],[.49,.52],[.40,.52],[.385,.50],[.26,.50],[.245,.53],[.15,.53]],96),mat({color:'#80858e',metalness:1,roughness:.32},{rough:turned}),g);
  const N=mat({color:'#a80f20',metalness:.25,roughness:.34},{rough:speck}),Sm=mat({color:'#c9ccd3',metalness:.85,roughness:.28},{rough:speck});
  for(let i=0;i<8;i++){const a=i*45*D;mesh(sector(.508,.638,a-20.6*D,a+20.6*D,-.5,.5,.014,18),i%2?Sm:N,g)}
  mesh(shaft(-1.25,1.75),mat({color:'#c8ccd3',metalness:1,roughness:.2},{rough:turned}),g);
  mesh(lathe([[.15,.56],[.215,.56],[.225,.57],[.225,.635],[.215,.645],[.15,.645]],64),mat({color:'#a4a8b0',metalness:1,roughness:.28},{rough:turned}),g);
  // shaft flat, so rotation reads on the front
  const kf=mesh(new RoundedBoxGeometry(.055,.05,.5,2,.012),mat({color:'#9a9ea7',metalness:1,roughness:.3}),g);kf.position.set(0,.148,1.4);
  return g}

const BW=2.7,BY0=.35,BY1=3.72; // board
function board(p){
  const PX=420,cw=Math.round(BW*PX),ch=Math.round((BY1-BY0)*PX);const mk=()=>{const c=document.createElement('canvas');c.width=cw;c.height=ch;return [c,c.getContext('2d')]};
  const [c1,a]=mk(),[c2,b]=mk();a.fillStyle='#101216';a.fillRect(0,0,cw,ch);b.fillStyle='#000';b.fillRect(0,0,cw,ch);
  const X=x=>(x+BW/2)*PX,Y=y=>(BY1-y)*PX;
  const route=(pts,w,ph,on=true)=>{ // draw; second canvas stores R=progress, G=mask, B=phase
    a.strokeStyle='#23272e';a.lineWidth=w*PX;a.lineJoin=a.lineCap='round';a.beginPath();pts.forEach(([x,y],i)=>i?a.lineTo(X(x),Y(y)):a.moveTo(X(x),Y(y)));a.stroke();
    if(!on)return;let L=0;const d=[0];for(let i=1;i<pts.length;i++){L+=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);d.push(L)}
    b.lineWidth=w*PX;b.lineCap='round';for(let i=1;i<pts.length;i++){const n=Math.max(2,Math.ceil((d[i]-d[i-1])/.02));for(let k=0;k<n;k++){const f=(d[i-1]+(d[i]-d[i-1])*k/n)/L,q=u=>[lerp(pts[i-1][0],pts[i][0],u),lerp(pts[i-1][1],pts[i][1],u)];const [x0,y0]=q(k/n),[x1,y1]=q((k+1)/n);b.strokeStyle=`rgb(${Math.round(f*255)},255,${Math.round(ph*100)})`;b.beginPath();b.moveTo(X(x0),Y(y0));b.lineTo(X(x1),Y(y1));b.stroke()}}};
  const FX=[-1.02,-.62,-.22,.22,.62,1.02],FY=2.62,MX=0,MY=3.2;
  // gate drive traces, MCU -> MOSFETs, 45 degree corners
  FX.forEach((x,i)=>{const s=(i-2.5)*.062,y1=MY-.3,dy=2.83+(Math.abs(i-2.5)-.5)*.045-0;const dx=x-s,k=Math.min(.05,Math.abs(dx)/2)*Math.sign(dx);route([[s,y1],[s,dy+.05],[s+k,dy],[x-k,dy],[x,dy-.05],[x,FY+.1]],.017,(i/2|0))});
  // fat phase outputs
  [0,1,2].forEach(i=>{const x=(FX[2*i]+FX[2*i+1])/2;route([[FX[2*i],FY-.12],[FX[2*i],2.39],[x,2.31],[x,2.16]],.075,i);route([[FX[2*i+1],FY-.12],[FX[2*i+1],2.39],[x,2.31],[x,2.16]],.075,i)});
  // quiet bus lines
  for(let i=0;i<7;i++){const y=MY+.21-i*.06;route([[.3,y],[.5+i*.022,y],[.62+i*.022,y+.12],[.62+i*.022,3.6]],.014,0,false);route([[-.3,y],[-.48-i*.022,y],[-.60-i*.022,y+.12],[-.60-i*.022,3.55]],.014,0,false)}
  for(let i=0;i<26;i++){const x=-1.25+2.5*rand(i+3),y=2.0+1.9*rand(i+40);a.fillStyle='#8a8f98';a.beginPath();a.arc(X(x),Y(y),3.2,0,7);a.fill();a.fillStyle='#050506';a.beginPath();a.arc(X(x),Y(y),1.5,0,7);a.fill()}
  a.strokeStyle='#5b616b';a.lineWidth=2;a.strokeRect(X(-.33),Y(MY+.33),.66*PX,.66*PX);FX.forEach(x=>a.strokeRect(X(x-.16),Y(FY+.2),.32*PX,.4*PX));
  for(const [x,y] of [[-1.24,3.61],[1.24,3.61]]){a.fillStyle='#b9914e';a.beginPath();a.arc(X(x),Y(y),30,0,7);a.fill()}
  const tx=c=>{const t=new T.CanvasTexture(c);t.anisotropy=8;return t};const m1=tx(c1);m1.colorSpace=T.SRGBColorSpace;const m2=tx(c2);m2.generateMipmaps=false;m2.minFilter=T.LinearFilter;
  pcbU={tE:{value:m2},uT:{value:0},uOn:{value:0},uC:U.cur};
  const bm=mat({map:m1,roughness:.42,metalness:.15},{u:pcbU,pars:'uniform sampler2D tE;uniform float uT,uOn;uniform vec3 uC;',
    emis:'{vec4 e=texture2D(tE,vMapUv);float ph=floor(e.b*2.55+.5);float c=ph<.5?uC.x:ph<1.5?uC.y:uC.z;float head=smoothstep(0.,.02,uOn*1.4-e.r);float w=.5+.5*cos(6.2832*(e.r*1.3-uT*1.7+ph/3.));totalEmissiveRadiance+=vec3(.60,.80,1.25)*smoothstep(.4,.9,e.g)*head*(.16+.9*w*w*w+.55*abs(c))*min(1.,uOn*3.);}'});
  const g=new T.Group();g.position.set(0,-Y0,-1.42);p.add(g);
  const slab=new T.Mesh(new T.PlaneGeometry(BW,BY1-BY0),bm);slab.receiveShadow=true;slab.position.set(0,(BY0+BY1)/2,.031);g.add(slab);
  const edge=mesh(new RoundedBoxGeometry(BW+.02,BY1-BY0+.02,.06,2,.012),mat({color:'#2b2f27',roughness:.5}),g);edge.position.set(0,(BY0+BY1)/2,-.001);
  const blk=mat({color:'#141519',roughness:.38,metalness:.1},{rough:speck}),tin=mat({color:'#d5d8de',metalness:1,roughness:.24});
  const B=(w,h,d,x,y,m=blk,r=.012)=>{const q=mesh(new RoundedBoxGeometry(w,h,d,2,Math.min(r,d*.45)),m,g);q.position.set(x,y,.031+d/2);return q};
  B(.5,.5,.07,MX,MY);const pins=new T.InstancedMesh(new T.BoxGeometry(.018,.07,.018),mat({color:'#a9adb5',metalness:.8,roughness:.55,envMapIntensity:.7}),48);const mm=new T.Matrix4(),qr=new T.Quaternion();let k=0;for(let i=0;i<12;i++)for(let s=0;s<4;s++){const o=(i-5.5)*.037,r=.275;const v=[[o,r],[o,-r],[r,o],[-r,o]][s];qr.setFromAxisAngle(new T.Vector3(0,0,1),s>1?Math.PI/2:0);mm.compose(new T.Vector3(MX+v[0],MY+v[1],.045),qr,new T.Vector3(1,1,1));pins.setMatrixAt(k++,mm)}g.add(pins);
  const dot=mesh(new T.CircleGeometry(.02,24),mat({color:'#3a3c42',roughness:.7}),g,false);dot.position.set(MX-.19,MY+.19,.103);
  FX.forEach(x=>{B(.26,.2,.085,x,FY-.01);B(.27,.075,.03,x,FY+.115,tin,.006);for(const o of [-.08,0,.08])B(.036,.09,.03,x+o,FY-.14,tin,.004)});
  // bulk capacitors + connector + passives
  for(const [x,y,r] of [[1.0,3.38,.16],[1.0,3.02,.16]]){const c=mesh(lathe([[0,0],[r,0],[r,.05],[r-.012,.065],[r,.08],[r,.40],[r-.02,.42],[r-.05,.415],[0,.415]],56),mat({color:'#24262c',roughness:.3,metalness:.4}),g);c.position.set(x,y,.031);const t=mesh(new T.CircleGeometry(r-.03,48),mat({color:'#c9ccd2',metalness:1,roughness:.3}),g,false);t.position.set(x,y,.449)}
  B(.32,.56,.2,-1.02,3.2,mat({color:'#34363d',roughness:.45}),.02);for(let i=0;i<4;i++)B(.2,.07,.03,-1.0,3.39-.127*i,mat({color:'#08080a',roughness:.8}),.004).position.z=.235;
  const sg=[[-.62,2.98],[-.62,2.9],[.62,2.93],[.62,3.02],[-.42,3.6],[-.3,3.6],[-.18,3.6],[.12,3.6],[.24,3.6],[.36,3.6],[-.7,2.24],[.7,2.24]];sg.forEach(([x,y],i)=>{B(.07,.04,.03,x,y,i%3?mat({color:'#8a6a4c',roughness:.5}):blk,.004);B(.016,.044,.032,x-.034,y,tin,.003);B(.016,.044,.032,x+.034,y,tin,.003)});
  ledU=mat({color:'#55585f',emissive:'#ffffff',emissiveIntensity:0});const ld=B(.05,.03,.02,.5,3.44,ledU,.004);
  // three phase leads from the board to the back of the windings
  const wm=mat({color:'#1d1e23',roughness:.5,metalness:0,envMapIntensity:.8});
  [0,1,2].forEach(i=>{const x=(FX[2*i]+FX[2*i+1])/2,ang=(90+(1-i)*30)*D;B(.2,.13,.1,x,2.11,mat({color:'#c9a45c',metalness:1,roughness:.3}),.015);
    const e=new T.Vector3(1.0*Math.cos(ang),1.0*Math.sin(ang)+Y0,.85);mesh(tube([new T.Vector3(x,2.11,.09),new T.Vector3(x,2.16,.26),new T.Vector3(lerp(x,e.x,.5),2.46,.5),new T.Vector3(e.x,e.y+.1,.72),e],.042,48,14),wm,g)});
  // the whole board can recede once its moment is over
  const seen=new Set([wm]);g.traverse(o=>{const m=o.material;if(!m||seen.has(m))return;seen.add(m);const f=m.onBeforeCompile,k=m.customProgramCacheKey();m.onBeforeCompile=(s,r)=>{f.call(m,s,r);s.uniforms.uBD=boardDim;s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uBD;').replace('#include <opaque_fragment>','outgoingLight*=uBD;\n#include <opaque_fragment>')};m.customProgramCacheKey=()=>k+'|bd'});
}
function buildFlux(p){
  const g=new T.RingGeometry(.16,1.29,160,1);
  flux=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{th:{value:0},a:{value:0},rev:{value:0},tt:{value:0}},
    vertexShader:'varying vec2 p;void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec2 p;uniform float th,a,rev,tt;
    void main(){float r=length(p),f=atan(p.y,p.x);
      // flux funnels through the 12 teeth, spreads again in the yoke
      float k=.80*smoothstep(.66,.78,r)*(1.-smoothstep(1.0,1.14,r));float fs=f+k*sin(12.*f)/12.;
      float e=4.*(fs-th);
      float up=smoothstep(.20,.60,r),dn=1.-smoothstep(.98,1.285,r);
      float Az=up*dn*(sin(e)-.38*smoothstep(.55,.72,r)*cos(e));   // rotor field + stator field leading by 90 electrical degrees
      float c=Az*3.4;float w=fwidth(c);float d=abs(fract(c)-.5)/max(w,1e-4);
      float line=smoothstep(1.55,.55,d),halo=exp(-d*.33)*.20;float ok=smoothstep(.55,.2,w);
      float s=cos(e)*(r-.2)*7.;float flow=.55+.75*pow(.5+.5*cos(s*2.2-tt*5.),3.);
      float R=smoothstep(rev*1.0+.02,rev*1.0-.14,abs(r-.66)*1.55);
      float edge=smoothstep(.17,.26,r)*(1.-smoothstep(1.24,1.29,r));
      gl_FragColor=vec4(vec3(.72,.86,1.18)*(line*1.5*flow+halo*.8)*ok*a*R*edge,1.);}`}));
  flux.position.z=FZ;p.add(flux);flux.renderOrder=5;S.noReflect.push(flux)}
function buildGhosts(p){const U0=ghosts.U={a:{value:0},d:{value:0}},fm=ghostMat(U0),sm=ghostMat(U0,{rim:1.1}),em=ghostMat(U0,{edge:true});
  const dm=ghostMat(U0);dm.colorWrite=false;dm.depthWrite=true; // depth first, so hidden lines stay hidden
  const cz=1.2,g=new T.Group();p.add(g);ghosts.g=g;ghosts.com=new T.Group();g.add(ghosts.com);
  const add=(geo,m,par,o=6)=>{const z=mesh(geo,m,par,false);z.receiveShadow=false;z.renderOrder=o};
  const solid=(geo,par,rods=true)=>{add(geo,dm,par,5.5);add(geo,rods?fm:sm,par);if(rods)add(edgeRods(geo),em,par,7)};
  const RC=.36,parts=[];for(let i=0;i<12;i++){const a=i*30*D,h=15*D-.03;parts.push(sector(.2,RC,a-h,a+h,cz-.2,cz+.2,0,8))}
  solid(mergeGeometries(parts),ghosts.com);
  for(const a of [8*D,188*D]){const q=new T.Group();q.rotation.z=a;g.add(q);const hw=.125,aa=Math.asin(hw/(RC+.004)),s=new T.Shape();s.moveTo(.64,-hw);s.lineTo(.64,hw);s.absarc(0,0,RC+.004,aa,-aa,true);s.closePath();
    const b=new T.ExtrudeGeometry(s,{depth:.28,bevelEnabled:false,curveSegments:12});b.translate(0,0,cz-.14);solid(b,q);
    const pts=[];for(let i=0;i<=90;i++){const u=i/90,t=u*5*2*Math.PI;pts.push(new T.Vector3(.655+.2*u,.085*Math.cos(t),cz+.085*Math.sin(t)))}solid(tube(pts,.0125,220,7),q,false);
    const cap=new T.BoxGeometry(.035,.3,.34);cap.translate(.878,0,cz);solid(cap,q);ghosts.push({q})}
  S.noReflect.push(g)}

let ROOT;
export async function init(root){ROOT=root;
  U={cur:{value:new T.Vector3()},coil:[{value:0},{value:0},{value:0}]};
  S=studio(root,{shadowR:3});G=new T.Group();G.position.y=Y0;S.scene.add(G);M=new T.Group();M.rotation.y=YAW;G.add(M);
  stator(M);rotor=buildRotor(M);board(M);buildFlux(M);buildGhosts(M);
  // low cradle so the bare stator sits on the floor
  const cr=mat({color:'#1a1b20',roughness:.5,metalness:.2},{rough:speck});for(const z of [-.36,.36]){const q=mesh(sector(1.305,1.36,-118*D,-62*D,z-.07,z+.07,.01,24),cr,M)}
  S.led=new T.PointLight('#bcd2ff',0,4,1.8);S.led.position.set(0,1.75,-.15);M.add(S.led);
  cam=camPath([
    {t:23.8,p:[2.0,5.0,14.2],l:[.10,2.3,-.2],f:28,ap:0},
    {t:25.5,p:[1.2,5.0,13.6],l:[.10,2.33,-.2],f:28,ap:0},
    {t:26.45,p:[.3,4.7,12.7],l:[.12,2.36,-.2],f:28,ap:.3},
    {t:27.3,p:[-2.6,3.2,10.4],l:[-.14,1.98,.3],f:27,ap:.5},
    {t:28.15,p:[-2.4,3.1,10.0],l:[-.14,1.98,.3],f:27,ap:.5},
    {t:28.8,p:[-1.0,3.6,11.4],l:[-.30,2.12,.4],f:27,ap:.5},
    {t:30.0,p:[-.5,3.5,10.8],l:[-.30,2.08,.4],f:27,ap:.5}]);
  const K=(words,o)=>{const f=kinetic(root,words,o);return (t,out,od=.22)=>{f(t);const k=E.inn(prog(t,out,out+od));f.box.style.opacity=1-k;f.box.style.transform=`translateY(${-26*k}px)`;f.box.style.visibility=k>=1?'hidden':''}};
  txt=[[K([{t:24.52,s:'ברשלס'}],{size:180,y:250,weight:900,lh:1}),25.38],
    [K([{t:25.62,s:'בקרה'},{t:25.92,s:'אלקטרונית'}],{size:126,y:262,weight:800,lh:1.02,left:40,right:40,dur:.32}),26.56,.2],
    [K([{t:26.84,s:'שדות'},{t:27.16,s:'מגנטיים'}],{size:146,y:256,weight:800,lh:1.02,left:40,right:40}),28.02],
    [K([{t:28.32,s:'מחליפים'},{t:28.7,s:'את',br:1},{t:28.84,s:'פעולת'},{t:29.18,s:'המברשות'}],{size:122,y:246,weight:800,lh:1.06,left:50,right:50}),29.72]];
}
export async function render(t){
  ROOT.style.opacity=prog(t,start,start+.1).toFixed(3);
  const th=theta(t),on=E.sine(prog(t,ON,ON+.45));rotor.rotation.z=th;
  const c=[0,1,2].map(i=>cur(i*30*D,th)*on);U.cur.value.set(...c);c.forEach((v,i)=>U.coil[i].value=v);
  pcbU.uT.value=t-ON;pcbU.uOn.value=E.io(prog(t,ON,ON+.75));ledU.emissiveIntensity=5*on*(1-E.sine(prog(t,26.4,27)));S.led.intensity=on*1.3;
  const fl=E.sine(prog(t,26.58,27.1)),fo=1-E.sine(prog(t,28.0,28.32));flux.visible=fl*fo>0;const fu=flux.material.uniforms;fu.th.value=th;fu.a.value=fl*fo;fu.rev.value=E.out(prog(t,26.58,27.5));fu.tt.value=t;
  // dim the set a touch so the field reads
  const q=fl*(1-.45*E.sine(prog(t,28.1,28.6)));S.scene.environmentIntensity=.8-.42*q;S.key.intensity=2.2-1.3*q;S.rim.intensity=1.3-.5*q;S.wallU.g.value=1-.62*fl;
  // ghosted brushes: appear as a memory of the old mechanism, back away from the shaft, erode
  const ga=E.sine(prog(t,28.22,28.6)),gd=E.sine(prog(t,28.95,29.62));ghosts.g.visible=ga>0&&gd<1;ghosts.U.a.value=ga;ghosts.U.d.value=gd;ghosts.com.rotation.z=th;ghosts.forEach(b=>b.q.position.set(0,0,0).add(new T.Vector3(Math.cos(b.q.rotation.z),Math.sin(b.q.rotation.z),0).multiplyScalar(.24*E.sine(prog(t,28.8,29.6)))));
  const k=cam(t);S.look([k.p[0]+.06*Math.sin(t*.8),k.p[1]+.02*Math.sin(t*1.2),k.p[2]],k.l,k.f);
  const F=new T.Vector3(0,0,.6);M.updateWorldMatrix(true,false);F.applyMatrix4(M.matrixWorld);S.fin.uniforms.focus.value=S.cam.position.distanceTo(F);S.fin.uniforms.ap.value=k.ap;
  S.fin.uniforms.dim.value=(.04+.96*E.sine(prog(t,23.9,24.55)))*(1-.96*E.sine(prog(t,29.6,29.98)));
  boardDim.value=1-.86*E.sine(prog(t,26.5,26.9));
  S.fin.uniforms.top.value.set(.97*E.sine(prog(t,26.5,26.9)),lerp(.70,.64,E.sine(prog(t,28,28.5))));S.fin.uniforms.topw.value=.10;
  S.render(t);for(const [f,o,d] of txt)f(t,o,d);
}
