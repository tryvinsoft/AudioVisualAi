/** Renderiza cena.html por frame. Uso: node render.mjs saida.mp4 | node render.mjs --frames 10,20 pasta */
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { once } from 'node:events';
import { existsSync } from 'node:fs';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),bm=path.resolve(here,'../../../ferramentas/browser-motion');
const puppeteer=(await import(createRequire(path.join(bm,'package.json')).resolve('puppeteer-core'))).default;
const files={'/cena.html':here+'/cena.html','/tempos.json':here+'/tempos.json','/three.module.js':bm+'/node_modules/three/build/three.module.js','/three.core.js':bm+'/node_modules/three/build/three.core.js','/Outfit-Variable.ttf':here+'/Outfit-Variable.ttf'};
const server=createServer(async(q,r)=>{const f=files[q.url];if(q.url==='/favicon.ico')return r.writeHead(204).end();if(!f)return r.writeHead(404).end();r.setHeader('Content-Type',f.endsWith('.js')?'text/javascript':f.endsWith('.json')?'application/json':f.endsWith('.ttf')?'font/ttf':'text/html');r.end(await readFile(f))});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const args=process.argv.slice(2),still=args[0]==='--frames';
if(!still&&existsSync(args[0]))throw Error('Escolha uma saída nova.');
const gpu=process.env.STUDIO_SOFTWARE_GL?['--use-angle=swiftshader','--enable-unsafe-swiftshader']:['--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist'];
const browser=await puppeteer.launch({executablePath:process.env.PUPPETEER_EXECUTABLE_PATH||'/usr/bin/google-chrome',headless:true,args:gpu,protocolTimeout:120000});
try{
 const page=await browser.newPage();let bad='';page.on('pageerror',e=>{bad=e.message;console.error('ERRO',e.message)});page.on('console',m=>{if(m.type()==='error')console.error(m.text())});
 await page.setViewport({width:1080,height:1920,deviceScaleFactor:1});await page.goto(`http://127.0.0.1:${server.address().port}/cena.html`);
 await page.waitForFunction('window.ready',{timeout:60000});const total=await page.evaluate('TOTAL');
 const snap=async(f,o)=>{await page.evaluate(f=>drawFrame(f),f);if(bad)throw Error(bad);return Buffer.from(await page.screenshot(o))};
 if(still){await mkdir(args[2],{recursive:true});for(const f of args[1].split(',').map(Number))await writeFile(`${args[2]}/f${String(f).padStart(4,'0')}.jpg`,await snap(f,{type:'jpeg',quality:88}))}
 else{const {fps}=JSON.parse(await readFile(here+'/tempos.json'));const ff=spawn('ffmpeg',['-v','error','-n','-f','image2pipe','-c:v','mjpeg','-framerate',String(fps),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-r',String(fps),args[0]],{stdio:['pipe','inherit','inherit']});const end=once(ff,'close');
  for(let f=0;f<total;f++){if(!ff.stdin.write(await snap(f,{type:'jpeg',quality:96})))await once(ff.stdin,'drain');if(f%120===0)console.log(f,'/',total)}ff.stdin.end();const [code]=await end;if(code)throw Error('ffmpeg '+code)}
}finally{await browser.close();server.close()}
