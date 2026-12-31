// poses.json -> transparent PNG per puppet per frame.  node render.js poses.json outdir [worker/of]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{const [,,J,O,wk='0/1']=process.argv;const [w,n]=wk.split('/').map(Number);const jobs=JSON.parse(fs.readFileSync(J)).filter((_,i)=>i%n===w);
const b=await chromium.launch(),p=await b.newPage();await p.goto('file://'+__dirname+'/page.html');await p.evaluate(()=>document.fonts.load('20px "Archivo Black"'));
for(const j of jobs){const f=path.join(O,j.file);fs.mkdirSync(path.dirname(f),{recursive:true});const d=await p.evaluate(j=>{const q=document.getElementById('k');q.width=Math.round(1400*j.s);q.height=Math.round(2050*j.s);drawPuppet(q.getContext('2d'),j.name,j.pose,j.light,j.s);return q.toDataURL('image/png')},j);fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'))}
await b.close();console.log('sprites',jobs.length)})()
