// Finds the face in every woman portrait -> face_<from>.json parts, merged into tools/dat164/faces.json (used by patch164.py).
// Needs: npm i @vladmandic/face-api served at localhost:8123/fa and the repository's art folder at /art. usage: node faces164.cjs <from> <to>
const {chromium}=require('playwright');const fs=require('fs');const A=''+process.cwd()+'/';
const h=fs.readFileSync(A+'index.html','utf8');const g=n=>JSON.parse(h.match(new RegExp('^const '+n+' = (\\{.*?\\});','m'))[1]);
const VAR=g('ART_VAR'),HAS=g('ART_HAS'),FULL=g('ART_FULL');const i=h.indexOf('window.__TQ_DATA__=')+19;
const fem=[...h.slice(i,h.indexOf('\n',i)).matchAll(/"id":\s*"(O\d{4})"/g)].map(m=>m[1]);const ids=[...new Set([...Object.keys(VAR),...Object.keys(FULL)])];
const L=[];for(const id of ids){const c=Math.max((VAR[id]||[])[0]||0,(HAS[id]||'').includes('p')?1:0);for(let n=0;n<c;n++){const f=n?`art/fp/${id}_${n+1}.webp`:`art/${(FULL[id]||'').includes('p')?'f':''}p/${id}.webp`;if(fs.existsSync(A+f))L.push([id,n,f]);else console.log('thiếu',f)}}
const [a0,a1]=[+process.argv[2]||0,+process.argv[3]||1e9];L.splice(a1);L.splice(0,a0);
(async()=>{const T=Date.now();const b=await chromium.launch();const K=1,P=[];const out={};let miss=[];
await Promise.all([...Array(K)].map(async(_,k)=>{const p=await b.newPage();await p.goto('http://localhost:8123/fa/package.json');await p.addScriptTag({url:'/fa/dist/face-api.js'});
await p.evaluate(async()=>{await faceapi.tf.setBackend('webgl');await faceapi.tf.ready();await faceapi.nets.tinyFaceDetector.loadFromUri('/fa/model')});
for(let j=k;j<L.length;j+=K){const [id,n,f]=L[j];const r=await p.evaluate(async u=>{const im=new Image();im.src=u;await im.decode();let best=null;for(const s of [320,512]){const d=await faceapi.detectAllFaces(im,new faceapi.TinyFaceDetectorOptions({inputSize:s,scoreThreshold:.35}));for(const x of d)if(!best||x.score>best.s)best={s:x.score,x:(x.box.x+x.box.width/2)/im.width,y:(x.box.y+x.box.height/2)/im.height,h:x.box.height/im.height,w:im.width/im.height};if(best&&best.s>.6)break}return best},'/'+f);
if(r)(out[id]=out[id]||[]).push([n,+r.x.toFixed(2),+r.y.toFixed(2),+r.h.toFixed(2),+r.w.toFixed(2),+r.s.toFixed(2)]);else miss.push(f)}}));
await b.close();for(const id in out)out[id].sort((a,b)=>a[0]-b[0]);fs.writeFileSync('/tmp/w/face_'+a0+'.json',JSON.stringify(out));console.log(Date.now()-T,'ảnh',L.length,'có mặt',L.length-miss.length,'không',miss.length,miss.slice(0,10).join(' '),'id',ids.length,Object.keys(out).length)})();
