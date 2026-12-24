// Shared 3D studio + motor part builders for s3/s4. Pure functions of t only.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {W,H,clamp,lerp,rand} from '../engine.js';
export {T,mergeGeometries,RoundedBoxGeometry};
export const D=Math.PI/180;

// cheaper soft shadow: 9 bilinear-free taps instead of three's 25+
T.ShaderChunk.shadowmap_pars_fragment=T.ShaderChunk.shadowmap_pars_fragment.replace('#if defined( SHADOWMAP_TYPE_PCF )',`#if defined( SHADOWMAP_TYPE_PCF_SOFT )
  vec2 ts=vec2(1.)/shadowMapSize*shadowRadius;shadow=0.;
  float rn=6.2831*fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
  for(int i=0;i<8;i++){float a=float(i)*2.39996+rn;shadow+=texture2DCompare(shadowMap,shadowCoord.xy+vec2(cos(a),sin(a))*sqrt((float(i)+.5)/8.)*ts,shadowCoord.z);}shadow*=.125;
 #elif defined( SHADOWMAP_TYPE_PCF )`).replace('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )','#elif 0');
// ---------- studio ----------
export function studio(root,{shadowR=3.2}={}){
  const r=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});
  r.setPixelRatio(1);r.setSize(W,H);r.domElement.style.cssText='position:absolute;left:0;top:0';root.append(r.domElement);
  r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1;
  const scene=new T.Scene();scene.background=new T.Color(0x000000);
  // softbox environment
  const env=new T.Scene();env.background=new T.Color(0x030305);
  const box=(c,i,w,h,x,y,z)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);env.add(m)};
  box('#eef0f8',6,9,3.2,1,9,-3);         // big overhead, slightly behind
  box('#ffffff',5,2.0,9,9,4,3);          // right strip
  box('#ffb583',8,2.4,9,-9,2.2,-2.4);       // warm copper rim, left
  box('#f1eded',1.5,5,1.4,-4,-1.2,9);    // low warm kicker front
  box('#eceef6',2.2,7,2.6,2,5,9.5);      // soft front fill
  box('#aab6ee',2.4,8,3,2,3,-10);          // cool back glow
  const pm=new T.PMREMGenerator(r);scene.environment=pm.fromScene(env,.025).texture;scene.environmentIntensity=.8;
  // lights
  const key=new T.DirectionalLight('#fff1e4',2.2);key.position.set(3.2,7.5,5);key.castShadow=true;key.shadow.mapSize.set(2048,2048);
  Object.assign(key.shadow.camera,{left:-shadowR,right:shadowR,top:shadowR,bottom:-shadowR,near:1,far:20});key.shadow.bias=-.0006;key.shadow.normalBias=.03;key.shadow.radius=4;key.target.position.set(0,1.2,0);
  const rim=new T.DirectionalLight('#ffb07a',1.3);rim.position.set(-7,2.8,-1.2);
  const cool=new T.DirectionalLight('#c3cdf5',.8);cool.position.set(2,4,-7);
  const fill=new T.DirectionalLight('#f3f0ff',.55);fill.position.set(1.5,1.6,9);scene.add(key,key.target,rim,cool,fill);
  // backdrop
  const wallU={g:{value:1},c:{value:new T.Vector2(1.2,3.4)}};
  const wall=new T.Mesh(new T.PlaneGeometry(60,40),new T.ShaderMaterial({uniforms:wallU,vertexShader:'varying vec3 p;void main(){vec4 w=modelMatrix*vec4(position,1.);p=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader:'varying vec3 p;uniform float g;uniform vec2 c;void main(){vec2 d=(p.xy-c)/vec2(4.6,4.4);float k=exp(-dot(d,d)*1.1);gl_FragColor=vec4((vec3(.0022,.0022,.0042)+vec3(.040,.040,.060)*k)*g,1.);}'}));
  wall.position.set(0,20,-7);scene.add(wall);
  // mirror floor
  const rr=new T.WebGLRenderTarget(W/2,H/2,{type:T.HalfFloatType,samples:0});
  const fU={tR:{value:null},tB:{value:null},m:{value:new T.Matrix4()},rip:{value:0},ph:{value:0},o:{value:new T.Vector3()},k:{value:.42},fall:{value:.33}};
  const floor=new T.Mesh(new T.PlaneGeometry(60,40),new T.ShaderMaterial({uniforms:fU,
    vertexShader:'varying vec4 q;varying vec3 p;uniform mat4 m;void main(){vec4 w=modelMatrix*vec4(position,1.);p=w.xyz;q=m*w;gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader:`varying vec4 q;varying vec3 p;uniform sampler2D tR,tB;uniform float rip,ph,k,fall;uniform vec3 o;
    void main(){vec2 u=q.xy/q.w;vec2 d=p.xz-o.xz;float l=length(d);float dl=l-1.0;
      float wv=sin(l*11.-ph)*exp(-max(dl,0.)*.55)*smoothstep(0.,.5,l);
      u+=rip*wv*vec2(d.x/l*.012,.022);
      float far=clamp((p.z-o.z)*.45-.1,0.,1.);
      vec3 c=mix(texture2D(tR,u).rgb,texture2D(tB,u).rgb,.08+.92*far);vec3 V=normalize(cameraPosition-p);float fr=k*(.55+.9*pow(1.-V.y,3.));
      float fd=exp(-l*l*.05*fall*3.);
      vec3 b=vec3(.0016,.0016,.0028)+vec3(.010,.0085,.009)*rip*max(wv,0.)*exp(-l*.35)*1.6;
      gl_FragColor=vec4(b+c*fr*fd,1.);}`}));
  floor.rotation.x=-Math.PI/2;scene.add(floor);
  const bg=scene.background,preM=new T.MeshBasicMaterial({color:0,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:2});
  // post
  const main=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,samples:4});main.depthTexture=new T.DepthTexture(W,H,T.UnsignedIntType);
  const q=(w,h)=>new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthBuffer:false});
  const r1=q(W/4,H/4),r2=q(W/4,H/4),r3=q(W/8,H/8),r4=q(W/8,H/8);fU.tR.value=r1.texture;fU.tB.value=r3.texture;const half=q(W/2,H/2),b1=q(W/4,H/4),b2=q(W/4,H/4),b3=q(W/8,H/8),b4=q(W/8,H/8);
  const fs=new T.Scene(),fc=new T.OrthographicCamera(-1,1,1,-1,0,1),fm=new T.Mesh(new T.PlaneGeometry(2,2));fm.frustumCulled=false;fs.add(fm);
  const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const sm=(u,f)=>new T.ShaderMaterial({uniforms:u,vertexShader:vs,fragmentShader:'varying vec2 v;'+f,depthTest:false,depthWrite:false});
  const copy=sm({t:{value:null},mx:{value:20}},'uniform float mx;uniform sampler2D t;void main(){gl_FragColor=vec4(texture2D(t,v).rgb*min(1.,mx/max(1e-4,max(texture2D(t,v).r,max(texture2D(t,v).g,texture2D(t,v).b)))),1.);}');
  const bright=sm({t:{value:null}},'uniform sampler2D t;void main(){vec3 c=min(texture2D(t,v).rgb,vec3(12.));float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(1.1,2.6,l),1.);}');
  const blur=sm({t:{value:null},d:{value:new T.Vector2()}},'uniform sampler2D t;uniform vec2 d;void main(){vec3 c=vec3(0.);float s=0.;for(int i=-6;i<=6;i++){float w=exp(-float(i*i)/14.);c+=texture2D(t,v+d*float(i)).rgb*w;s+=w;}gl_FragColor=vec4(c/s,1.);}');
  const fin=sm({t:{value:main.texture},h:{value:half.texture},b:{value:b1.texture},bb:{value:b3.texture},z:{value:main.depthTexture},near:{value:.1},far:{value:60},focus:{value:8},ap:{value:0},bloom:{value:.55},shake:{value:new T.Vector2()},heat:{value:0},tm:{value:0},hc:{value:new T.Vector3(.5,.5,.3)},top:{value:new T.Vector2(0,.2)},topw:{value:.17},dim:{value:1},ex:{value:1.12}},`
    uniform sampler2D t,h,b,bb,z;uniform float near,far,focus,ap,bloom,heat,tm,dim,ex,topw;uniform vec2 shake,top;uniform vec3 hc;
    float lz(vec2 u){float d=texture2D(z,u).x;return near*far/(far-d*(far-near));}
    float coc(float d){return clamp((d-focus)/d*ap,-1.,1.);}
    float hh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    void main(){vec2 u=v;
      if(heat>0.){vec2 e=(v-hc.xy)/vec2(hc.z*1.2,hc.z);float m=exp(-dot(e,e))*heat;u+=m*vec2(sin(v.y*70.-tm*9.)+.6*sin(v.y*127.-tm*13.+v.x*20.),.4*sin(v.y*50.-tm*7.+v.x*31.))*.0011;}
      vec3 c=texture2D(t,u).rgb;
      if(dot(shake,shake)>1e-9){c=c*.4+texture2D(t,u+shake).rgb*.24+texture2D(t,u-shake).rgb*.24+texture2D(t,u+shake*2.1).rgb*.06+texture2D(t,u-shake*2.1).rgb*.06;}
      if(ap>0.){float d=lz(u);float k=coc(d);float R=abs(k)*17.;
        // let blurred foreground spill over sharp areas a little
        vec3 a=c*.6;float s=.6;float mx=abs(k);
        float RR=max(R,3.);
        if(R>.6){for(int i=0;i<22;i++){float an=float(i)*2.39996;float q=sqrt((float(i)+.5)/22.)*RR;vec2 uu=u+vec2(cos(an),sin(an))*q/vec2(1080.,1920.);float ck=abs(coc(lz(uu)))*17.;float w=(lz(uu)>d+.02)?clamp(ck/ max(q,1.),0.,1.)*1.:clamp(ck/max(q,1.),0.05,1.);vec3 g=min(texture2D(h,uu).rgb,vec3(6.));a+=g*w;s+=w;}
          c=mix(c,a/s,smoothstep(.6,2.,R));}}
      c+=(texture2D(b,u).rgb*.6+texture2D(bb,u).rgb*.75)*bloom;
      vec2 p=v-.5;c*=1.-dot(p,p)*.55;c*=dim;c*=1.-top.x*smoothstep(top.y,top.y+topw,v.y);
      gl_FragColor=vec4(c*ex,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      gl_FragColor.rgb+=(hh(gl_FragCoord.xy+floor(tm*30.)*7.13)-.5)*.014;
    }`);
  const pass=(m,to)=>{fm.material=m;r.setRenderTarget(to);r.render(fs,fc)};
  const cam=new T.PerspectiveCamera(28,W/H,.1,60),vc=new T.PerspectiveCamera(28,W/H,.1,60);
  const st={r,scene,cam,key,rim,cool,wall,wallU,floor,fU,fin,env,noReflect:[],
    look(p,l,fov=28){cam.fov=fov;cam.position.set(...p);cam.up.set(0,1,0);cam.lookAt(...l);cam.updateProjectionMatrix();cam.updateMatrixWorld();
      vc.fov=fov;vc.position.set(p[0],-p[1],p[2]);vc.up.set(0,-1,0);vc.lookAt(l[0],-l[1],l[2]);vc.updateProjectionMatrix();vc.updateMatrixWorld();
      const m=fU.m.value;m.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);m.multiply(vc.projectionMatrix).multiply(vc.matrixWorldInverse)},
    px(v){const p=v.clone().project(cam);return [(p.x*.5+.5)*W,(.5-p.y*.5)*H]},
    render(t){fin.uniforms.tm.value=t;fin.uniforms.near.value=cam.near;fin.uniforms.far.value=cam.far;
      floor.visible=wall.visible=false;const vis=st.noReflect.map(o=>o.visible);st.noReflect.forEach(o=>o.visible=false);
      r.setRenderTarget(rr);r.render(scene,vc);const bl=(a,b,w,h)=>{blur.uniforms.t.value=a.texture;blur.uniforms.d.value.set(1.2/w,0);pass(blur,b);blur.uniforms.t.value=b.texture;blur.uniforms.d.value.set(0,1.2/h);pass(blur,a)};copy.uniforms.mx.value=2.5;copy.uniforms.t.value=rr.texture;pass(copy,r1);bl(r1,r2,W/1.1,H/1.4);copy.uniforms.t.value=r1.texture;pass(copy,r3);bl(r3,r4,W/8,H/11);copy.uniforms.mx.value=20;
      floor.visible=wall.visible=true;st.noReflect.forEach((o,i)=>o.visible=vis[i]);
      r.shadowMap.autoUpdate=false;r.setRenderTarget(main);if(st.pre!==false){const hid=[];scene.traverse(o=>{if(o.isMesh&&o.visible&&(o.material.transparent||o.material.isShaderMaterial)){hid.push(o);o.visible=false}});scene.overrideMaterial=preM;r.render(scene,cam);scene.overrideMaterial=null;hid.forEach(o=>o.visible=true);r.autoClear=false;scene.background=null;r.render(scene,cam);r.autoClear=true;scene.background=bg}else r.render(scene,cam);r.shadowMap.autoUpdate=true;
      copy.uniforms.t.value=main.texture;pass(copy,half);bright.uniforms.t.value=half.texture;pass(bright,b1);
      bl(b1,b2,W/4,H/4);copy.uniforms.t.value=b1.texture;pass(copy,b3);bl(b3,b4,W/8,H/8);bl(b3,b4,W/10,H/10);
      pass(fin,null);r.setRenderTarget(null)}};
  (window.__st??=[]).push(st);return st}

// smooth camera path through keys [{t,p,l,f,ap,fo}]; each segment eased, never fully static thanks to caller drift
export function camPath(keys){const ss=x=>x*x*x*(x*(6*x-15)+10);return t=>{let i=0;while(i<keys.length-2&&t>=keys[i+1].t)i++;const a=keys[i],b=keys[i+1],k=ss(clamp((t-a.t)/(b.t-a.t)));const m=(x,y)=>x.map((v,j)=>lerp(v,y[j],k));return {p:m(a.p,b.p),l:m(a.l,b.l),f:lerp(a.f,b.f,k),ap:lerp(a.ap||0,b.ap||0,k),k}}}

// ---------- materials ----------
const NOISE=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
// inject: {u:{name:{value}}, pars, color, rough, emis}  GLSL snippets; vL = object-space position (after instancing)
export function mat(o,inj){const m=new T.MeshStandardMaterial(o);if(inj){m.onBeforeCompile=s=>{Object.assign(s.uniforms,inj.u||{});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vL;varying vec3 vLN;').replace('#include <begin_vertex>','#include <begin_vertex>\nvec4 lp=vec4(position,1.);vec3 ln=normal;\n#ifdef USE_INSTANCING\nlp=instanceMatrix*lp;ln=mat3(instanceMatrix)*ln;\n#endif\nvL=lp.xyz;vLN=ln;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vL;varying vec3 vLN;\n'+NOISE+(inj.pars||''))
   .replace('#include <color_fragment>','#include <color_fragment>\n'+(inj.color||''))
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+(inj.rough||''))
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+(inj.emis||''))};
  m.customProgramCacheKey=()=>JSON.stringify([inj.pars,inj.color,inj.rough,inj.emis])}return m}
export const HEAT='vec3 heatc(float h){h=clamp(h,0.,1.);return vec3(1.7,.0,.0)*smoothstep(.0,.45,h)*h+vec3(1.6,.62,.06)*smoothstep(.3,1.,h)*h+vec3(.6,.55,.3)*smoothstep(.8,1.,h);}';
// emissive heat keeps form: brightest where the surface faces the viewer
export const FACE='(.18+.82*pow(clamp(dot(normalize(vNormal),normalize(vViewPosition)),0.,1.),1.5))';
export const turned='roughnessFactor*=.82+.36*n3(vec3(length(vL.xy)*90.,atan(vL.y,vL.x)*2.,vL.z*90.));';
export const speck='roughnessFactor*=.9+.2*n3(vL*190.);';

// ---------- geometry ----------
export const mesh=(g,m,p,cast=true)=>{const x=new T.Mesh(g,m);x.castShadow=cast;x.receiveShadow=true;p&&p.add(x);return x};
export const lathe=(pts,seg=96)=>{const g=new T.LatheGeometry(pts.map(([a,b])=>new T.Vector2(a,b)),seg);g.rotateX(Math.PI/2);return g};
export function sector(ri,ro,a0,a1,z0,z1,bev=.012,seg=48){const s=new T.Shape();const b=bev;s.absarc(0,0,ro-b,a0+b/ro,a1-b/ro,false);s.absarc(0,0,ri+b,a1-b/ri,a0+b/ri,true);s.closePath();
  const g=new T.ExtrudeGeometry(s,{depth:z1-z0-2*b,bevelEnabled:b>0,bevelThickness:b,bevelSize:b,bevelSegments:2,curveSegments:seg});g.translate(0,0,z0+b);return g}
export function tube(pts,rad,seg,rs=8,closed=false){return new T.TubeGeometry(new T.CatmullRomCurve3(pts,closed,'centripetal'),seg,rad,rs,closed)}
// polar outline of slotted lamination. teeth point outward (out=true) or inward.
export function shaft(z0,z1,rad=.15){const c=.025;return lathe([[0,z0],[rad-c,z0],[rad,z0+c],[rad,z1-c],[rad-c,z1],[.05,z1],[.03,z1-.05],[0,z1-.06]],64)}
// ghost material: smoked-glass faces, fresnel rim, red only on the narrow dissolve front. edge=true: the thin outline strokes
export function ghostMat(U,{edge=false,rim=.5}={}){return new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,uniforms:{...U,rim:{value:rim}},
  vertexShader:'varying vec3 n,e,l;varying float rr;void main(){rr=length(position.xy);l=position;vec4 w=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=-w.xyz;gl_Position=projectionMatrix*w;}',
  fragmentShader:'varying vec3 n,e,l;varying float rr;uniform float a,d,rim;'+NOISE+`void main(){
    float q=.06+.80*clamp((rr-.18)/.9,0.,1.)+.09*n3(l*55.)+.05*n3(l*130.);float x=q-d*1.1;if(d>0.&&x<0.)discard;
    float ed=d>0.?smoothstep(.035,0.,x):0.;vec3 cool=vec3(.74,.84,1.);
    ${edge?'vec3 c=cool*.95;float al=.9;':'float f=pow(1.-abs(dot(normalize(n),normalize(e))),2.6);vec3 c=cool*(.035+f*rim);float al=.34;'}
    c=mix(c,vec3(1.5,.10,.13),ed*${edge?'1.':'.75'});gl_FragColor=vec4(c*a,al*a);}`})}
// outline strokes with real thickness: a thin square rod along every hard edge
export function edgeRods(geo,th=.0055,deg=32){const e=new T.EdgesGeometry(geo,deg).attributes.position,parts=[],A=new T.Vector3(),B=new T.Vector3(),m=new T.Matrix4(),q=new T.Quaternion(),X=new T.Vector3(1,0,0);
  for(let i=0;i<e.count;i+=2){A.fromBufferAttribute(e,i);B.fromBufferAttribute(e,i+1);const L=A.distanceTo(B);if(L<1e-4)continue;q.setFromUnitVectors(X,B.clone().sub(A).normalize());parts.push(new T.BoxGeometry(L+th*.6,th,th,Math.max(1,Math.ceil(L/.05)),1,1).applyMatrix4(m.compose(A.clone().lerp(B,.5),q,new T.Vector3(1,1,1))))}
  return mergeGeometries(parts)}
// thin leader line in screen space (svg)
export function leader(root){const s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.setAttribute('viewBox','0 0 1080 1920');s.style.cssText='position:absolute;inset:0;width:1080px;height:1920px';
  const p=document.createElementNS(s.namespaceURI,'polyline'),c=document.createElementNS(s.namespaceURI,'circle');p.setAttribute('fill','none');p.setAttribute('stroke','#fff');p.setAttribute('stroke-width','3');p.setAttribute('stroke-linejoin','round');c.setAttribute('fill','#e3182d');c.setAttribute('r','0');s.append(p,c);root.append(s);
  return (pts,k,o)=>{s.style.opacity=o;let L=0;const d=[];for(let i=1;i<pts.length;i++){d.push(Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));L+=d[i-1]}let rem=L*k;const out=[pts[0]];for(let i=1;i<pts.length&&rem>0;i++){const f=Math.min(1,rem/d[i-1]);out.push([lerp(pts[i-1][0],pts[i][0],f),lerp(pts[i-1][1],pts[i][1],f)]);rem-=d[i-1]}
    p.setAttribute('points',out.map(q=>q.map(z=>z.toFixed(1)).join()).join(' '));const z=clamp(k*4);c.setAttribute('cx',pts[0][0]);c.setAttribute('cy',pts[0][1]);c.setAttribute('r',9*z)}}
