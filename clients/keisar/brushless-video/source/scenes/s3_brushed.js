import {C,E,clamp,lerp,prog,rand,el,kinetic} from '../engine.js';
import {T,D,studio,camPath,mat,mesh,lathe,sector,tube,shaft,leader,HEAT,FACE,turned,speck,mergeGeometries,RoundedBoxGeometry} from './motor3d.js';
export const start=14.4,end=24.0;
const SN=150;
const N=12,RC=.42,BA=12*D,MA=-6*D,CZ=1.27,Y0=1.3,YAW=-36*D; // slots, commutator radius, brush axis, magnet axis, commutator z
let S,cam,G,rotor,brushes=[],U,sparks,dust,glow,hl,txt,lead,lab;
const phase=t=>{ // rotor angle: quick, eases slower for the macro, never reverses
  const w=x=>1.5*E.sine(prog(x,16.7,17.6))*(1-E.sine(prog(x,19.3,20.1)))+1.6*E.sine(prog(x,21.7,22.4));let a=0;const n=240;const h=(t-14)/n;for(let i=0;i<n;i++)a+=(4.2-w(14+(i+.5)*h))*h;return a};
const wear=t=>.12*prog(t,17.6,19.4)+.88*E.sine(prog(t,21.75,23.7));

function buildArmature(){
  const g=new T.Group();
  // lamination: 12 T-shaped teeth
  const s=new T.Shape(),R=.82,rs=.46,wt=.062,tip=.075;
  for(let i=0;i<N;i++){const a=i*2*Math.PI/N;const pt=(r,w)=>[r*Math.cos(a)-w*Math.sin(a),r*Math.sin(a)+w*Math.cos(a)];const half=Math.PI/N-.035;
    const q=[pt(rs,-wt),pt(R-tip,-wt),[(R-.035)*Math.cos(a-half),(R-.035)*Math.sin(a-half)]];q.forEach(([x,y],j)=>(i==0&&j==0)?s.moveTo(x,y):s.lineTo(x,y));
    s.absarc(0,0,R,a-half,a+half,false);s.lineTo((R-.035)*Math.cos(a+half),(R-.035)*Math.sin(a+half));s.lineTo(...pt(R-tip,wt));s.lineTo(...pt(rs,wt))}
  s.closePath();
  const lg=new T.ExtrudeGeometry(s,{depth:.034,bevelEnabled:true,bevelThickness:.007,bevelSize:.007,bevelSegments:1,curveSegments:5});
  const steel=mat({color:'#8d9199',metalness:.95,roughness:.36},{u:{uH:U.heat},pars:'uniform float uH;'+HEAT,rough:speck,emis:'totalEmissiveRadiance+=heatc(uH*.5*smoothstep(1.0,.4,length(vL.xy)))*.25;'});
  const nL=32,im=new T.InstancedMesh(lg,steel,nL),m=new T.Matrix4();for(let i=0;i<nL;i++)im.setMatrixAt(i,m.makeTranslation(0,0,-1.05+i*.052));im.castShadow=im.receiveShadow=true;g.add(im);
  // lap winding: each coil goes from the outer layer in slot i to the inner layer in slot i+5
  const zF=.62,zB=-1.06,parts=[],wire=.0215;
  for(let i=0;i<N;i++)for(let k=0;k<6;k++){const a0=(i+.5)*2*Math.PI/N,sp=5*2*Math.PI/N;const dk=(k%3-1)*.046,dl=(k/3|0)*.046;
    const end=(z,dir,A0,SP)=>{const p=[];for(let j=0;j<=16;j++){const u=j/16;const a=A0+SP*u;const x=clamp((u-.36)/.28);const r=lerp(.715+dl*.6,.50+dl*.6,x*x*(3-2*x));const h=.05+(.27+dk*.9)*Math.pow(Math.sin(Math.PI*u),.75);p.push(new T.Vector3(r*Math.cos(a+dk*.35*(1-Math.sin(Math.PI*u))),r*Math.sin(a+dk*.35*(1-Math.sin(Math.PI*u))),z+dir*h))}return p};
    const f=end(zF,1,a0,sp),b=end(zB,-1,a0,sp);
    parts.push(tube([new T.Vector3(f[0].x,f[0].y,zF-.12),...f,new T.Vector3(f[16].x,f[16].y,zF-.12)],wire,54,7));
    parts.push(tube([new T.Vector3(b[0].x,b[0].y,zB+.1),...b,new T.Vector3(b[16].x,b[16].y,zB+.1)],wire,26,5));
    if(k<3){const a=a0+dk*.9;parts.push(tube([new T.Vector3(.735*Math.cos(a),.735*Math.sin(a),zB),new T.Vector3(.735*Math.cos(a),.735*Math.sin(a),zF)],wire*1.1,1,6))}}
  // leads to commutator risers
  for(let i=0;i<N;i++){const a=(i+.5)*2*Math.PI/N,b=a+.1;parts.push(tube([new T.Vector3(.62*Math.cos(a-.12),.62*Math.sin(a-.12),.84),new T.Vector3(.6*Math.cos(a-.03),.6*Math.sin(a-.03),.93),new T.Vector3(.56*Math.cos(a),.56*Math.sin(a),1.0),new T.Vector3(.525*Math.cos(a),.525*Math.sin(a),1.035),new T.Vector3(.475*Math.cos(a),.475*Math.sin(a),1.025)],.02,24,7))}
  const bead=[];for(let i=0;i<N;i++){const a=(i+.5)*2*Math.PI/N,b=new T.SphereGeometry(.042,18,12);b.scale(1.05,.95,.62);b.rotateZ(a);b.translate(.505*Math.cos(a),.505*Math.sin(a),1.03);bead.push(b)}
  mesh(mergeGeometries(bead),mat({color:'#b9a48f',metalness:1,roughness:.3},{rough:speck}),g); // solder joints
  const cu=mat({color:'#c9642c',metalness:1,roughness:.27},{u:{uH:U.heat},pars:'uniform float uH;'+HEAT,rough:speck,emis:'{float f=.72+.5*n3(vL*3.1);float e=smoothstep(-.6,.95,vL.z);totalEmissiveRadiance+=heatc(uH*f*(.42+.5*e))*.27*'+FACE+';}'});
  mesh(mergeGeometries(parts.map(p=>p.toNonIndexed())),cu,g);
  mesh(lathe([[.15,-1.3],[.46,-1.3],[.46,.7],[.4,.8],[.15,.8]],48),mat({color:'#15151a',roughness:.6,metalness:.1}),g); // insulated hub
  // commutator
  const cp=[];for(let i=0;i<N;i++){const a=(i+.5)*2*Math.PI/N,h=Math.PI/N-.022; // bars sit in line with the slots, so each lead lands on its riser
    cp.push(sector(.25,RC,a-h,a+h,1.0,1.56,.008,10));cp.push(sector(.36,.53,a-h*.62,a+h*.62,.955,1.03,.008,6))}
  const cm=mat({color:'#e08a50',metalness:1,roughness:.24},{u:{uH:U.heat,uW:U.wear,uP:U.patina},pars:'uniform float uH,uW,uP;'+HEAT+'float band(){return smoothstep(.185,.15,abs(vL.z-1.27))*smoothstep(.40,.41,length(vL.xy));}',
    color:'{float b=band();float g=n3(vec3(vL.z*170.,1.,2.));float an=n3(vec3(atan(vL.y,vL.x)*9.,vL.z*14.,3.));float k=b*(.38*uP+uW*(.62+.6*g*(.4+an)));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.03,.022,.021),clamp(k,0.,.95));}',
    rough:'{float b=band();float g=n3(vec3(vL.z*170.,1.,2.));roughnessFactor=mix(roughnessFactor*(.85+.3*n3(vec3(vL.z*200.,atan(vL.y,vL.x)*2.,0.))),.5+.35*g,b*clamp(.35*uP+uW,0.,1.));}',
    emis:'totalEmissiveRadiance+=heatc(uH*(.4+.35*band()))*.2*'+FACE+';'});
  mesh(mergeGeometries(cp),cm,g);
  mesh(lathe([[.15,.9],[.404,.9],[.404,1.545],[.3,1.575],[.15,1.575]],64),mat({color:'#1a1512',roughness:.7}),g); // mica
  mesh(shaft(-1.75,2.0),mat({color:'#c8ccd3',metalness:1,roughness:.2},{rough:turned}),g);
  mesh(lathe([[.15,1.6],[.235,1.6],[.25,1.615],[.25,1.7],[.235,1.715],[.15,1.715]],64),mat({color:'#8f939b',metalness:1,roughness:.3},{rough:turned}),g);
  return g}

// constant-topology helix / tube that can be re-posed every frame
function poseTube(m,pts,rad,seg,rs){const g=tube(pts,rad,seg,rs);if(m.userData.ok){m.geometry.attributes.position.copyArray(g.attributes.position.array);m.geometry.attributes.normal.copyArray(g.attributes.normal.array);m.geometry.attributes.position.needsUpdate=m.geometry.attributes.normal.needsUpdate=true}else{m.geometry=g;m.userData.ok=1;m.frustumCulled=false}}
const L0=.44;
function buildBrush(ang,parent){
  const g=new T.Group();g.rotation.z=ang;g.position.z=CZ;parent.add(g);
  const hw=.115,dz=.3,b=.012;const s=new T.Shape();const aa=Math.asin(hw/RC);
  s.moveTo(RC*Math.cos(aa),-hw);s.lineTo(RC+L0,-hw);s.lineTo(RC+L0,hw);s.lineTo(RC*Math.cos(aa),hw);s.absarc(0,0,RC,aa,-aa,true);
  const bg=new T.ExtrudeGeometry(s,{depth:dz-2*b,bevelEnabled:true,bevelThickness:b,bevelSize:.006,bevelSegments:2,curveSegments:14});bg.translate(0,0,-dz/2+b);
  const base=bg.attributes.position.array.slice();
  const carbon=mat({color:'#4a4a50',metalness:.35,roughness:.55},{u:{uH:U.heat},pars:'uniform float uH;'+HEAT,color:'diffuseColor.rgb*=.7+.7*n3(vL*45.)*n3(vL*13.);',rough:'roughnessFactor*=.75+.5*n3(vL*70.);',emis:'totalEmissiveRadiance+=heatc(uH*.95*smoothstep(.62,.40,vL.x))*.4;'});
  const br=mesh(bg,carbon,g);
  const brass=mat({color:'#c9a45c',metalness:1,roughness:.26},{rough:speck});
  const box=(w,h,d,x,y,z,m=brass)=>{const q=mesh(new RoundedBoxGeometry(w,h,d,2,.007),m,g);q.position.set(x,y,z);return q};
  const x0=.60,x1=1.19,cx=(x0+x1)/2,th=.024,yo=hw+.02;
  box(x1-x0,th,dz+.06,cx,yo,0);box(x1-x0,th,dz+.06,cx,-yo,0);box(x1-x0,2*yo+th,th,cx,0,-dz/2-.03);
  box(x1-x0,.055,th,cx,yo-.018,dz/2+.024);box(x1-x0,.055,th,cx,-yo+.018,dz/2+.024); // front lips
  box(th*1.3,2*yo+th,dz+.07,x1,0,0);
  // terminal tab + rivet
  const tab=box(.17,.1,.02,x1+.09,0,.02);const rv=mesh(new T.SphereGeometry(.026,20,12),mat({color:'#d9dbe0',metalness:1,roughness:.2}),g);rv.position.set(x1+.02,0,dz/2+.02);rv.visible=false;
  // phenolic mount
  const ph=mat({color:'#17171b',metalness:.05,roughness:.5},{rough:speck});box(.5,.46,.06,1.0,0,-dz/2-.075,ph);
  [[.88,.19],[.88,-.19],[1.13,.19],[1.13,-.19]].forEach(([x,y])=>{const q=mesh(new T.CylinderGeometry(.021,.021,.02,20),mat({color:'#c5c8ce',metalness:1,roughness:.25}),g);q.rotation.x=Math.PI/2;q.position.set(x,y,-dz/2-.04)});
  const sp=mesh(new T.BufferGeometry(),mat({color:'#d6d9df',metalness:1,roughness:.18}),g);
  const pig=mesh(new T.BufferGeometry(),mat({color:'#c9703a',metalness:1,roughness:.38}),g);
  return {g,pose(L,jit){const a=bg.attributes.position,n=base.length;for(let i=0;i<n;i+=3){const x=base[i];const k=clamp((x-RC)/L0);a.array[i]=x-(L0-L)*(x>RC+.1?1:0)*1+jit}a.needsUpdate=true;
    const top=RC+L+jit,e=x1-.015,p=[];const turns=6.5,n2=96;for(let i=0;i<=n2;i++){const u=i/n2;const v=u<.09?u/.09*.035:u>.91?1-(1-u)/.09*.035:.035+(u-.09)/.82*.93;const th=u*turns*2*Math.PI;p.push(new T.Vector3(top+.012+(e-top-.024)*v,.078*Math.cos(th),.085*Math.sin(th)))}poseTube(sp,p,.0115,260,7);
    poseTube(pig,[new T.Vector3(top-.05,.03,dz/2-.01),new T.Vector3(top-.045,.035,dz/2+.05),new T.Vector3(lerp(top,x1,.35),.075,dz/2+.13),new T.Vector3(lerp(top,x1,.8),.04,dz/2+.12),new T.Vector3(x1+.05,.0,dz/2+.03),new T.Vector3(x1+.1,0,.03)],.0135,50,7)}}}

let ROOT;
export async function init(root){ROOT=root;
  U={heat:{value:0},wear:{value:0},patina:{value:1}};
  S=studio(root);G=new T.Group();G.position.set(0,Y0,0);S.scene.add(G);const M=new T.Group();M.rotation.y=YAW;G.add(M);G.M=M;
  const can=mat({color:'#aeb0b6',metalness:1,roughness:.3},{rough:'roughnessFactor*=1.+(.2*n3(vec3(atan(vL.y,vL.x)*4.,vL.z*150.,1.))-.1)*step(.9,abs(dot(normalize(vLN.xy+1e-5),normalize(vL.xy))));'});
  const red=mat({color:'#7a0711',metalness:.0,roughness:.62,envMapIntensity:.5});
  const c0=-24*D,c1=117*D,zA=-1.45,zB=.98;
  mesh(sector(1.13,1.2,c1,c0+2*Math.PI,zA,zB,.01,96),can,M);
  for(const a of [c0,c1]){const q=mesh(new RoundedBoxGeometry(.062,.006,zB-zA-.02,1,.002),red,M);q.position.set(1.165*Math.cos(a)+(a==c0?-1:1)*.0*Math.sin(a),1.165*Math.sin(a),(zA+zB)/2);q.rotation.z=a}
  // rolling sleeve that opens the cutaway
  G.sleeve=new T.Group();M.add(G.sleeve);mesh(sector(1.206,1.262,c0-.03,c1+.03,zA+.02,zB-.02,.01,72),can,G.sleeve);
  for(const z of [-1.2,.74]){const rib=mesh(sector(1.25,1.285,c0-.03,c1+.03,z-.05,z+.05,.01,72),can,G.sleeve)}
  // rear bell
  mesh(lathe([[.2,-1.47],[.2,-1.62],[.42,-1.66],[.95,-1.62],[1.12,-1.55],[1.2,-1.46],[1.2,-1.4],[1.13,-1.4]],128),can,M);
  mesh(lathe([[1.128,-1.3],[1.128,-1.44],[1.1,-1.47],[.2,-1.47]],96),mat({color:'#23242a',metalness:.2,roughness:.65,envMapIntensity:.5,side:T.DoubleSide},{rough:speck}),M);
  // front ring that carries the brush gear
  mesh(sector(1.02,1.2,c1,c0+2*Math.PI,.985,1.04,.008,96),mat({color:'#1c1d22',metalness:.0,roughness:.7,envMapIntensity:.45},{rough:speck}),M);
  mesh(sector(1.02,1.12,c0,c1,1.0,1.04,.008,64),mat({color:'#1c1d22',metalness:.0,roughness:.7,envMapIntensity:.45},{rough:speck}),M);
  // two ferrite magnet arcs
  const fer=mat({color:'#4a4c55',metalness:.35,roughness:.46},{color:'diffuseColor.rgb*=.88+.24*n3(vL*90.);',rough:speck});
  for(const a of [MA,MA+Math.PI])mesh(sector(.865,1.125,a-54*D,a+54*D,-1.15,.72,.022,56),fer,M);
  rotor=buildArmature();M.add(rotor);
  brushes=[buildBrush(BA,M),buildBrush(BA+Math.PI,M)];
  // sparks, dust, heat light
  // streak: head at +x, tapering to a black (additive = transparent) tail
  const sg=new T.CylinderGeometry(.5,.06,1,6,6);sg.rotateZ(-Math.PI/2);{const p=sg.attributes.position,c=new Float32Array(p.count*3);for(let i=0;i<p.count;i++)c.fill(Math.pow(p.getX(i)+.5,1.8),i*3,i*3+3);sg.setAttribute('color',new T.BufferAttribute(c,3))}
  sparks=new T.InstancedMesh(sg,new T.MeshBasicMaterial({color:'#fff',vertexColors:true,transparent:true,depthWrite:false,blending:T.AdditiveBlending}),SN);sparks.frustumCulled=false;sparks.setColorAt(0,new T.Color());M.add(sparks);
  dust=new T.InstancedMesh(new T.IcosahedronGeometry(1,0),mat({color:'#3a3a3e',roughness:.8,metalness:.2}),130);dust.frustumCulled=false;M.add(dust);
  glow=new T.PointLight('#ff7a2a',0,3.2,1.8);glow.position.set(.35,.25,1.35);M.add(glow);
  S.arc=new T.PointLight('#ffc890',0,1.1,2);M.add(S.arc);
  S.noReflect.push(sparks,dust);
  // camera. World points: contact of right brush, etc.
  const w=(x,y,z)=>{const v=new T.Vector3(x,y,z).applyAxisAngle(new T.Vector3(0,1,0),YAW);return [v.x,v.y+Y0,v.z]};
  const ct=w(.56*Math.cos(BA),.56*Math.sin(BA),1.36),arm=w(.15,.3,.6);
  cam=camPath([
    {t:14.3,p:[1.3,5.1,15],l:[.02,1.72,0],f:28},
    {t:16.0,p:[.9,4.9,13.9],l:[-.02,1.72,.1],f:28},
    {t:16.95,p:[-.35,3.5,7.6],l:[ct[0]-.36,ct[1]+.36,ct[2]-.1],f:27,ap:.8},
    {t:17.75,p:[-.10,2.75,5.3],l:[ct[0]-.03,ct[1]+.17,ct[2]],f:26,ap:2.0},
    {t:19.45,p:[.15,2.6,4.9],l:[ct[0]-.02,ct[1]+.16,ct[2]],f:26,ap:2.0},
    {t:20.15,p:[-.6,4.8,14.2],l:[-.04,1.62,.1],f:28,ap:0},
    {t:20.85,p:[-.4,4.8,13.8],l:[-.04,1.62,.1],f:28,ap:0},
    {t:21.4,p:[.9,4.9,8.6],l:[arm[0]+.05,arm[1]+.28,arm[2]],f:26,ap:.6},
    {t:21.7,p:[.95,4.8,8.4],l:[arm[0]+.05,arm[1]+.28,arm[2]],f:26,ap:.6},
    {t:22.25,p:[-.05,2.65,4.9],l:[ct[0]+.10,ct[1]+.15,ct[2]],f:25,ap:2.0},
    {t:24.0,p:[.2,2.5,4.45],l:[ct[0]+.13,ct[1]+.13,ct[2]],f:25,ap:2.0}]);
  G.ct=new T.Vector3(...ct);
  // type
  const K=(words,o)=>{const f=kinetic(root,words,o);return (t,out,od=.22)=>{f(t);const k=E.inn(prog(t,out,out+od));f.box.style.opacity=1-k;f.box.style.transform=`translateY(${-26*k}px)`;f.box.style.visibility=k>=1?'hidden':''}};
  txt=[[K([{t:14.76,s:'במנועים',br:1},{t:15.14,s:'המסורתיים'}],{size:128,y:262,weight:800,lh:1.04}),15.76],
    [K([{t:17.64,s:'חיכוך'}],{size:190,y:262,weight:900,lh:1}),19.36],
    [K([{t:20.06,s:'רעש'}],{size:190,y:262,weight:900,lh:1,dur:.3}),20.76,.14],
    [K([{t:20.98,s:'התחממות'}],{size:176,y:262,weight:900,lh:1,dur:.3}),21.66,.13],
    [K([{t:21.86,s:'שחיקה'}],{size:190,y:262,weight:900,lh:1,dur:.3}),23.72]];
  lab=K([{t:16.06,s:'מברשות'},{t:16.58,s:'פחמן'}],{size:104,y:300,weight:800,lh:1});
  lead=leader(root);
}
const pulse=(t,a,b,c,d)=>E.sine(prog(t,a,b))*(1-E.sine(prog(t,c,d)));
export async function render(t){
  ROOT.style.opacity=prog(t,start,start+.1).toFixed(3);
  const M=G.M,noise=pulse(t,20.0,20.14,20.75,21.05),heat=pulse(t,20.88,21.35,21.9,22.7),w=wear(t);
  U.heat.value=heat+.10*pulse(t,17.7,18.3,19.3,19.8);U.wear.value=w;
  const ph=phase(t);rotor.rotation.z=ph;
  // sleeve rolls open
  G.sleeve.rotation.z=138*D*E.io(prog(t,14.62,15.75));
  // vibration: motor trembles, floor carries it outwards
  const vx=Math.sin(t*83)*.6+Math.sin(t*131+1)*.4,vy=Math.sin(t*97+2)*.6+Math.sin(t*149)*.4;
  const amp=noise*.011+.0012;G.position.set(vx*amp,Y0+vy*amp*.8,0);M.rotation.z=vx*noise*.004;
  S.fin.uniforms.shake.value.set((.0042+.0012*vx)*noise,.0014*noise*vy);
  S.fU.rip.value=noise;S.fU.ph.value=(t-20)*15;
  // brushes: follow commutator runout, get shorter
  const L=lerp(L0,.235,w);brushes.forEach((b,i)=>b.pose(L,.0025*Math.sin(ph*12+i)));
  glow.intensity=heat*1.6;
  const k=cam(t),dr=.05*Math.sin(t*.9);S.look([k.p[0]+dr,k.p[1]+.02*Math.sin(t*1.3),k.p[2]],k.l,k.f);
  // sparks at the trailing edge of the right brush; rotation is counter-clockwise so they leave upward
  const sa=pulse(t,17.55,17.75,19.25,19.55)+.55*pulse(t,22.1,22.5,23.4,23.9)+.25*pulse(t,16.6,17.1,17.5,17.7);
  const m=new T.Matrix4(),q=new T.Quaternion(),X=new T.Vector3(1,0,0),dir=new T.Vector3(),p=new T.Vector3(),c=new T.Color(),sc=new T.Vector3();
  const aE=BA+Math.asin(.115/RC),org=new T.Vector3(RC*Math.cos(aE),RC*Math.sin(aE),CZ);
  M.updateWorldMatrix(true,false);const wp=new T.Vector3(),px1=S.cam.position.distanceTo(G.ct)*2*Math.tan(k.f*D/2)/1920; // world size of one pixel at the contact
  for(let i=0;i<SN;i++){const life=.09+.07*rand(i),per=.42+.4*rand(i+9);const x=(t+rand(i+50)*per)/per;const n=Math.floor(x),age=(x-n)*per;const s=i*13.7+n*3.1;
    if(age>life||rand(s)>sa*.9){m.makeScale(0,0,0);sparks.setMatrixAt(i,m);continue}
    const rad=.12+.38*rand(s+1),sp=.85+.85*Math.pow(rand(s+2),1.5);dir.set(-Math.sin(aE)+rad*Math.cos(aE),Math.cos(aE)+rad*Math.sin(aE),(rand(s+3)-.4)*.5).normalize().multiplyScalar(sp);
    p.copy(org).addScaledVector(dir,age);p.z+=(rand(s+4)-.42)*.26;p.y-=1.6*age*age;const v=dir.clone();v.y-=3.2*age;const k=1-age/life,yy=S.px(wp.copy(p).applyMatrix4(M.matrixWorld))[1],vis=E.sine(prog(yy,530,640));q.setFromUnitVectors(X,v.clone().normalize());
    const len=Math.min(age,.045)*sp,wd=px1*(2+1.4*rand(s+5))*(.55+.45*k);p.addScaledVector(v.normalize(),-len/2);sc.set(len,wd,wd);m.compose(p,q,sc);sparks.setMatrixAt(i,m);c.setRGB((9*k+.8)*vis,(6.4*k*k+.25)*vis,(3.6*k*k*k+.02)*vis);sparks.setColorAt(i,c)}
  sparks.instanceMatrix.needsUpdate=true;sparks.instanceColor.needsUpdate=true;
  S.arc.position.copy(org).add(new T.Vector3(.02,.05,.05));S.arc.intensity=.5*sa*(.55+.18*Math.sin(t*9.3)+.12*Math.sin(t*14.1+1));
  // carbon dust: falls from the contact, heavier as the brush wears
  const da=.45*pulse(t,17.7,18.3,19.3,19.6)+1*pulse(t,21.9,22.5,30,31);
  for(let i=0;i<130;i++){const per=1.1+.7*rand(i+3),x=t/per+rand(i+70);const n=Math.floor(x),age=(x-n)*per,s=i*7.3+n*2.9;if(rand(s)>da){m.makeScale(0,0,0);dust.setMatrixAt(i,m);continue}
    const e=BA-Math.asin(.115/RC)*(1-.5*rand(s+8));p.set((RC+.01+.1*rand(s+1))*Math.cos(e)+(rand(s+2)-.35)*.22*age,(RC)*Math.sin(e)-.045-.10*age-.42*age*age,CZ+(rand(s+4)-.3)*.34+.1*age);
    q.setFromAxisAngle(sc.set(rand(s+5),rand(s+6),.3).normalize(),age*5);const r=(.0022+.0042*Math.pow(rand(s+7),3))*clamp(age*9)*clamp((per-age)*5);m.compose(p,q,sc.set(r,r*.7,r*1.2));dust.setMatrixAt(i,m)}
  dust.instanceMatrix.needsUpdate=true;
  const fw=G.ct;S.fin.uniforms.focus.value=S.cam.position.distanceTo(fw)*1.0;S.fin.uniforms.ap.value=k.ap;
  S.fin.uniforms.heat.value=heat;const hp=S.px(new T.Vector3(0,Y0+1.2,.3));S.fin.uniforms.hc.value.set(hp[0]/1080,1-hp[1]/1920,.28);
  S.fin.uniforms.dim.value=(.04+.96*E.sine(prog(t,14.42,15.1)))*(1-.96*E.sine(prog(t,23.55,24.0)));
  S.wallU.g.value=1-.35*k.ap/2.4;
  S.fin.uniforms.top.value.set(clamp(k.ap/1.2)*.94,.585);
  S.render(t);
  // type + leader
  for(const [f,o,d] of txt)f(t,o,d);lab(t,17.22);
  const tip=new T.Vector3((RC+.2)*Math.cos(BA),(RC+.2)*Math.sin(BA)+.03,CZ+.15);M.updateWorldMatrix(true,false);const a=S.px(tip.applyMatrix4(M.matrixWorld));
  const lk=E.io(prog(t,16.2,16.75));lead([a,[a[0]+70,a[1]-150],[a[0]+70,455]],lk,(t<16.15?0:1)*(1-prog(t,17.2,17.4)));
}
