// render edilmiş PNG'leri kırpar, tek tabakaya dizer, webp olarak oyuna koyar
const {spawn}=require('child_process'),fs=require('fs'),http=require('http'),D=__dirname.replace(/\\/g,'/')+'/../../',O=__dirname+'/out/';
http.createServer((q,r)=>{const f=O+decodeURIComponent(q.url.slice(1).split('?')[0]);if(q.url=='/'||!fs.existsSync(f)){r.writeHead(200,{'content-type':'text/html'});return r.end('<p>')}r.writeHead(200,{'content-type':'image/png'});r.end(fs.readFileSync(f))}).listen(8391);
const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9391','--user-data-dir='+__dirname+'/prof3','http://localhost:8391/']);const sl=ms=>new Promise(r=>setTimeout(r,ms));
const KY=Math.cos(40*Math.PI/180);
(async()=>{let t;for(let i=0;i<40;i++){try{t=await(await fetch('http://127.0.0.1:9391/json')).json();if(t.find(x=>x.type=='page'))break}catch{}await sl(300)}
const ws=new WebSocket(t.find(x=>x.type=='page').webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0,P={};ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id)P[d.id](d.result||d)};
const ev=async e=>{const r=await new Promise(r=>{P[++id]=r;ws.send(JSON.stringify({id,method:'Runtime.evaluate',params:{expression:e,awaitPromise:true,returnByValue:true}}))});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description);return r.result?.value};
await sl(800);
await ev(`load=n=>new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>j(Error(n));i.src='/'+n+'.png?'+Math.random()});cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
crop=async(n,ax,ay)=>{const i=await load(n),c=cv(i.width,i.height),g=c.getContext('2d');g.drawImage(i,0,0);const p=g.getImageData(0,0,c.width,c.height),d=p.data;let x0=1e9,y0=1e9,x1=0,y1=0;for(let y=0;y<c.height;y++)for(let x=0;x<c.width;x++){const o=(y*c.width+x)*4+3;if(d[o]<5)d[o]=0;else{x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}}g.putImageData(p,0,0);return{n,c,x:x0,y:y0,w:x1-x0+1,h:y1-y0+1,ax:Math.round(ax-x0),ay:Math.round(ay-y0)}};
tile=async n=>{const i=await load(n),W=1024,H=784,c=cv(i.width,i.height),g=c.getContext('2d');g.drawImage(i,0,0);const s=g.getImageData(0,0,i.width,i.height).data,o=cv(W,H),q=o.getContext('2d'),p=q.createImageData(W,H),mx=i.width-W,my=i.height-H,f=(a,m)=>{a=Math.min(1,a/m);return a*a*(3-2*a)};const at=(x,y,k)=>s[(y*i.width+x)*4+k];for(let y=0;y<H;y++)for(let x=0;x<W;x++){const a=f(x,mx),b=f(y,my);for(let k=0;k<3;k++){const v=(at(x,y,k)*a+(a<1?at(x+W,y,k)*(1-a):0))*b+(b<1?(at(x,y+H,k)*a+(a<1?at(x+W,y+H,k)*(1-a):0))*(1-b):0);p.data[(y*W+x)*4+k]=v}p.data[(y*W+x)*4+3]=255}q.putImageData(p,0,0);return o}`);
const save=(f,d)=>{const b=Buffer.from(d.split(',')[1],'base64');fs.writeFileSync(D+f,b);return b.length};
for(const x of ['img/diyar','img/yapi'])fs.mkdirSync(D+x,{recursive:true});
const S=160,pos={alamut:[1.2,1.85],pkale:[.95,1.24],kale:[.75,.95],peak:[.95,1.08],lake:[1.45,1.45*KY],tree:[.35,.5],rock:[.4,.4],koy:[.45,.5]};
const names=['alamut','pkale','kale',...[0,1,2,3,4].map(i=>'peak-'+i),...['00','01','10','11','yok'].map(i=>'lake-'+i),...[0,1,2,3,4,5].map(i=>'tree-'+i),'rock-1','rock-2','koy-0','koy-1'];
const halls=['fatih','kanuni','yavuz','barbaros','selahaddin','cengiz','timur','iskender','sezar','hannibal','napolyon','jeanne'];
const A={},B={};let tot=0;const only=process.argv[2];
for(const th of (only||'bahar,col,kis,gece').split(',')){
 const r=JSON.parse(await ev(`(async()=>{const L=[];for(const [n,x,y] of ${JSON.stringify(names.map(n=>[n,...pos[n.split('-')[0]].map(v=>v*S)]))}){const q=await crop('${th}-'+n,x,y);q.k=n;L.push(q)}L.sort((a,b)=>b.h-a.h);const W=1800;let x=0,y=0,h=0;const M={};for(const q of L){if(x+q.w>W){x=0;y+=h+2;h=0}q.X=x;q.Y=y;x+=q.w+2;h=Math.max(h,q.h);M[q.k]=[q.X,q.Y,q.w,q.h,q.ax,q.ay]}const c=cv(W,y+h),g=c.getContext('2d');for(const q of L)g.drawImage(q.c,q.x,q.y,q.w,q.h,q.X,q.Y,q.w,q.h);return JSON.stringify([M,c.toDataURL('image/webp',.91)])})()`));
 A[th]=r[0];let n=save('img/diyar/'+th+'.webp',r[1]),l=[n];
 l.push(save('img/diyar/'+th+'-zemin.webp',await ev(`tile('${th}-ground').then(c=>c.toDataURL('image/webp',.8))`)));
 for(const k of ['genis','dik'])if(fs.existsSync(O+th+'-'+k+'.png'))l.push(save(`img/diyar/${th}-${k}.webp`,await ev(`load('${th}-${k}').then(i=>{const c=cv(i.width,i.height);c.getContext('2d').drawImage(i,0,0);return c.toDataURL('image/webp',.86)})`)));
 if(fs.existsSync(O+th+'-genis.png'))l.push(save(`img/diyar/${th}-kucuk.webp`,await ev(`load('${th}-genis').then(i=>{const c=cv(264,156),g=c.getContext('2d'),w=i.width*.5;g.imageSmoothingQuality='high';g.drawImage(i,i.width*.11,i.height*.2,w,w*156/264,0,0,264,156);return c.toDataURL('image/webp',.8)})`)));
 let hs=0;for(const h of halls){const q=JSON.parse(await ev(`crop('${th}-hall-${h}',${1.35*S},${1.62*S}).then(q=>{const c=cv(q.w,q.h);c.getContext('2d').drawImage(q.c,-q.x,-q.y);return JSON.stringify([[0,0,q.w,q.h,q.ax,q.ay],c.toDataURL('image/webp',.91)])})`));B[th+'-'+h]=q[0];hs+=save(`img/yapi/${th}-${h}.webp`,q[1])}
 console.log(th,l.map(v=>(v/1024|0)+'K').join(' '),'yapılar',(hs/1024|0)+'K');}
for(const k of ['joker','raid'])save('img/tok-'+k+'.webp',await ev(`load('tok-${k}').then(i=>{const c=cv(180,180);c.getContext('2d').drawImage(i,0,0);return c.toDataURL('image/webp',.9)})`));
const M=JSON.parse(fs.readFileSync(__dirname+'/masts.json')),f=o=>'{ '+Object.entries(o).map(([k,v])=>`'${k}': [${v.map(x=>+x.toFixed(3)).join(', ')}]`).join(', ')+' }';
if(!only)fs.writeFileSync(__dirname+'/atlas.txt',`    // Görsel tabakalarındaki yerler: [x, y, en, boy, zemin noktası x, y] (kare başına ${S} piksel). Çizim aracının çıktısıdır.\n    const ATLAS = {\n${Object.entries(A).map(([t,o])=>'      '+t+': '+f(o)).join(',\n')}\n    };\n    const HALLBOX = ${f(B)};\n    const MASTS = ${f(M)};\n`);
ch.kill();process.exit()})().catch(e=>{console.log(e);ch.kill();process.exit(1)});
