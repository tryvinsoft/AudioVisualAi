/** Render one of the studio's editable reference clips using local dependencies. */
import { spawnSync } from 'node:child_process';
import { copyFile, mkdtemp, readFile, rm, stat } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const root = path.dirname(fileURLToPath(import.meta.url));
const [kind, output] = process.argv.slice(2);
if (!['hyperframes','three'].includes(kind) || !output?.endsWith('.mp4')) {
  throw Error('Uso: node render.mjs three|hyperframes novo-arquivo.mp4');
}
const chrome = process.env.PUPPETEER_EXECUTABLE_PATH || '/usr/bin/google-chrome';
const target = path.resolve(output);
try { await stat(target); throw Error('Escolha uma saída nova.'); }
catch (error) { if (error.code !== 'ENOENT') throw error; }
const work = await mkdtemp(path.join(tmpdir(),'studio-browser-motion-'));
const movie = path.join(work,'preview.mp4');
function run(command,args,env=process.env) {
  const proc=spawnSync(command,args,{stdio:'inherit',env});
  if (proc.error || proc.status !== 0) throw proc.error || Error(command+' terminou com código '+proc.status);
}

async function three() {
  const files = new Map([
    ['/index.html',path.join(root,'three.html')],
    ...['three.module.js','three.core.js'].map(s=>['/'+s,path.join(root,'node_modules/three/build',s)])
  ]);
  const server=createServer(async (req,res)=>{
    if (!files.has(req.url)) { res.writeHead(404).end(); return; }
    try {
      res.setHeader('Content-Type',req.url.endsWith('.js')?'text/javascript':'text/html');
      res.end(await readFile(files.get(req.url)));
    } catch { res.writeHead(500).end(); }
  });
  await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve);});
  let browser;
  try {
    browser=await puppeteer.launch({executablePath:chrome,headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
    const page=await browser.newPage();
    await page.setViewport({width:480,height:270,deviceScaleFactor:1});
    page.on('pageerror',e=>console.error(e.message));
    await page.goto('http://127.0.0.1:'+server.address().port+'/index.html');
    await page.waitForFunction(()=>typeof window.drawFrame==='function');
    for (let frame=0;frame<24;frame++) {
      await page.evaluate(t=>window.drawFrame(t),frame/12);
      await page.screenshot({path:path.join(work,'frame-'+String(frame).padStart(3,'0')+'.png')});
    }
  } finally { try { await browser?.close(); } finally { server.close(); } }
  run('ffmpeg',['-v','error','-framerate','12','-i',path.join(work,'frame-%03d.png'),'-c:v','libx264','-pix_fmt','yuv420p',movie]);
}

try {
  if (kind==='three') await three();
  else {
    await copyFile(path.join(root,'placa.html'),path.join(work,'index.html'));
    await copyFile(path.join(root,'node_modules/gsap/dist/gsap.min.js'),path.join(work,'gsap.min.js'));
    run(path.join(root,'node_modules/.bin/hyperframes'),['render',work,'--output',movie,'--fps','24','--quality','draft','--workers','1'],
      {...process.env,PUPPETEER_EXECUTABLE_PATH:chrome,HYPERFRAMES_NO_TELEMETRY:'1'});
  }
  // Publish only a finished file, preserving any output created concurrently.
  await copyFile(movie,target,1);
  console.log(target);
} finally { await rm(work,{recursive:true,force:true}); }
