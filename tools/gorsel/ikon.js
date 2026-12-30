// logo.py çıktısından (logo/tam, mask, arma) uygulama ikonlarını ve giriş ekranındaki armayı yazar
// kullanım: node ikon.js [logo klasörü]
const { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const D = path.join(__dirname, '../../'), L = process.argv[2] || path.join(__dirname, 'logo'), sl = ms => new Promise(r => setTimeout(r, ms));
const prof = fs.mkdtempSync(path.join(require('os').tmpdir(), 'ikon-'));
const ch = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--remote-debugging-port=9392', '--user-data-dir=' + prof, 'about:blank']);
(async () => {
  let t; for (let i = 0; i < 40; i++) { try { t = (await (await fetch('http://127.0.0.1:9392/json')).json()).find(x => x.type === 'page'); if (t) break; } catch {} await sl(300); }
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const P = {}; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) P[d.id](d.result); };
  const ev = async e => { const r = await new Promise(r => { P[++id] = r; ws.send(JSON.stringify({ id, method: 'Runtime.evaluate', params: { expression: e, awaitPromise: true, returnByValue: true } })); }); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description); return r.result.value; };
  for (const n of ['tam', 'mask', 'arma']) await ev(`(async()=>{const i=new Image();i.src='data:image/png;base64,${fs.readFileSync(path.join(L, n + '.png')).toString('base64')}';await i.decode();window.${n}=await createImageBitmap(i)})()`);
  // yarı yarıya küçülterek: küçük boylarda keskin kalır
  await ev(`cv=(w,h=w)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.imageSmoothingQuality='high';return[c,g]};
    kucult=(i,w,h=w)=>{let W=i.width,H=i.height;while(W/2>=w){W/=2;H/=2;const[c,g]=cv(W,H);g.drawImage(i,0,0,W,H);i=c}const[c,g]=cv(w,h);g.drawImage(i,0,0,w,h);return c};
    yuvarlak=()=>{const[c,g]=cv(1024);g.beginPath();g.roundRect(16,16,992,992,212);const a=g.createLinearGradient(0,0,0,1024);a.addColorStop(0,'#f3d58c');a.addColorStop(.5,'#b9852f');a.addColorStop(1,'#7d5518');g.fillStyle=a;g.fill();g.beginPath();g.roundRect(34,34,956,956,194);g.clip();g.drawImage(tam,34,34,956,956);return c};0`);
  const save = async (f, e) => { const b = Buffer.from((await ev(e)).split(',')[1], 'base64'); fs.writeFileSync(D + f, b); console.log(f, (b.length / 1024 | 0) + 'K'); };
  for (const s of [192, 512]) await save(`icon-${s}.png`, `kucult(yuvarlak(),${s}).toDataURL()`);
  await save('icon-512-maskable.png', `kucult(mask,512).toDataURL()`);
  await save('apple-touch-icon.png', `kucult(tam,180).toDataURL()`);
  await save('favicon.png', `kucult(arma,64).toDataURL()`);
  await save('img/logo.webp', `kucult(arma,320).toDataURL('image/webp',.92)`);
  ch.kill(); process.exit();
})();
