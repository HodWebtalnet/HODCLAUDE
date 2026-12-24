// node render.cjs stills <outdir> <scenes|all> t1 t2 ...   |  node render.cjs seq <outdir> <scenes|all> <tStart> <tEnd> [fps=30] [scale=1]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const [mode,out,sc,...r]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const T={'.js':'text/javascript','.html':'text/html','.woff2':'font/woff2','.json':'application/json','.jpg':'image/jpeg','.png':'image/png'};
const s=http.createServer((q,w)=>{const p=path.join(__dirname,decodeURI(q.url.split('?')[0]));if(!p.startsWith(__dirname)){w.writeHead(403);return w.end()}fs.readFile(p,(e,d)=>{w.writeHead(e?404:200,{'content-type':T[path.extname(p)]||'application/octet-stream'});w.end(d)})}).listen(0,'127.0.0.1');
await new Promise(f=>s.on('listening',f));
const scale=mode=='seq'?+(r[3]||1):1;
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>{if(!/GPU stall/.test(m.text()))console.log('[page]',m.text())});p.on('pageerror',e=>console.log('[err]',e.message));
await p.goto(`http://127.0.0.1:${s.address().port}/index.html${sc=='all'?'':'?scenes='+sc}`);await p.waitForFunction('window.ready',null,{timeout:60000});
const shot=async(t,f)=>{await p.evaluate(t=>renderFrame(t),t);await p.screenshot({path:f,type:'jpeg',quality:96})};const t0=Date.now();let n=0;
if(mode=='stills')for(const t of r){await shot(+t,path.join(out,`t${(+t).toFixed(2).padStart(5,'0')}.jpg`));n++}
else{const fps=+(r[2]||30);for(let i=Math.round(r[0]*fps);i<Math.round(r[1]*fps);i++){const f=path.join(out,String(i).padStart(5,'0')+'.jpg');await shot(i/fps,f);n++}}
console.log(n,'frames',((Date.now()-t0)/Math.max(1,n)).toFixed(0),'ms/frame');await b.close();s.close()})().catch(e=>{console.error(e);process.exit(1)});
