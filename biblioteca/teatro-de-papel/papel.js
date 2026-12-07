// Teatro de papel recortado para Three.js: camadas com espessura e sombra real, bonecos com juntas, letras de papel.
// Uso: const P = teatroDePapel(THREE, cena, semente). Exemplo completo em projetos/bolota-e-a-lua-da-poca/fonte/cena.html.
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,suave=t=>{t=clamp(t);return t*t*(3-2*t)},seg=(f,a,b)=>clamp((f-a)/(b-a)),S=(f,a,b)=>suave(seg(f,a,b));
export const mola=t=>t<=0?0:1-Math.exp(-5.5*t)*Math.cos(9*t),pulso=(f,a,b,c,d)=>S(f,a,b)*(1-S(f,c,d)),sin=Math.sin,cos=Math.cos,PI=Math.PI;
export function teatroDePapel(THREE,cena,semente=7){
let sd=semente;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647},rr=(a,b)=>a+(b-a)*rnd();
// papel: textura de fibras, lateral mais clara que a face
function tela(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
const grao=(()=>{const c=tela(512,512),x=c.getContext('2d'),d=x.createImageData(512,512);for(let i=0;i<d.data.length;i+=4){const v=238+rnd()*17;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);
 for(let i=0;i<900;i++){x.strokeStyle=`rgba(${rnd()<.5?'255,255,255':'150,140,130'},${rr(.1,.3)})`;x.lineWidth=rr(.5,1.5);x.beginPath();const a=rr(0,512),b=rr(0,512),t=rr(0,6.3);x.moveTo(a,b);x.quadraticCurveTo(a+cos(t)*9,b+sin(t)*9,a+cos(t+.5)*20,b+sin(t+.5)*20);x.stroke()}
 const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(.42,.42);t.anisotropy=8;t.colorSpace=THREE.SRGBColorSpace;return t})();
const mats={};function mat(cor,borda){const k=cor+(borda||'');if(!mats[k]){const c=new THREE.Color(cor);if(borda)c.lerp(new THREE.Color('#fff'),.32);mats[k]=new THREE.MeshStandardMaterial({color:c,map:borda?null:grao,bumpMap:borda?null:grao,bumpScale:.6,roughness:1})}return mats[k]}
function forma(pts,furos=[]){const s=new THREE.Shape(pts.map(p=>new THREE.Vector2(...p)));furos.forEach(f=>s.holes.push(new THREE.Path(f.map(p=>new THREE.Vector2(...p)))));return s}
function liso(pts,n=64,t=.5){return new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(p[0],p[1],0)),true,'catmullrom',t).getPoints(n).slice(0,-1).map(p=>[p.x,p.y])}
// recorte de tesoura: facetas leves em vez de curva perfeita
function oval(rx,ry,w=.02,n=26,a0=0,a1=2*PI){const o=[];for(let i=0;i<n;i++){const a=a0+(a1-a0)*i/(a1-a0<6.2?n-1:n),k=1+rr(-w,w);o.push([cos(a)*rx*k,sin(a)*ry*k])}return o}
function papel(pts,cor,z=0,pai=cena,{e=.035,x=0,y=0,r=0,furos=[],sombra=true}={}){const g=new THREE.ExtrudeGeometry(forma(pts,furos),{depth:e,bevelEnabled:false}),m=new THREE.Mesh(g,[mat(cor),mat(cor,1)]);m.position.set(x,y,z);m.rotation.z=r;m.castShadow=sombra;m.receiveShadow=true;pai.add(m);return m}
const grupo=(pai,x=0,y=0,z=0)=>{const g=new THREE.Group();g.position.set(x,y,z);pai.add(g);return g};
const pilula=(w,h,a=.5)=>liso([[-w,0],[-w*.8,h*.5],[-w*.9*a*2,h*.95],[0,h*1.06],[w*.9*a*2,h*.95],[w*.8,h*.5],[w,0],[0,-w*.8]],30);
function fita(pts,w,fech=false){const c=new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(p[0],p[1],0)),fech),n=22,A=[],B=[];for(let i=0;i<=n;i++){const p=c.getPoint(i/n),t=c.getTangent(i/n),k=w*(fech?1:.35+.65*sin(PI*i/n));A.push([p.x-t.y*k,p.y+t.x*k]);B.unshift([p.x+t.y*k,p.y-t.x*k])}return[...A,...B]}
// brilho aditivo
const halo=(()=>{const c=tela(256,256),x=c.getContext('2d'),g=x.createRadialGradient(128,128,0,128,128,128);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,255,255,.42)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,256,256);return new THREE.CanvasTexture(c)})();
function luz(cor,s,o,x,y,z,pai=cena){const m=new THREE.Sprite(new THREE.SpriteMaterial({map:halo,color:cor,transparent:true,opacity:o,blending:THREE.AdditiveBlending,depthWrite:false}));m.scale.set(s,s,1);m.position.set(x,y,z);pai.add(m);return m}
// rosto: funções que recebem o estado do frame
function olho(pai,x,y,z,s,pele){const g=grupo(pai,x,y,z);g.scale.setScalar(s);const ab=grupo(g),br=papel(oval(.19,.23,.01,30),'#fffaf0',0,ab,{e:.012}),pu=grupo(ab,0,0,.014);papel(oval(.125,.155,.01,26),'#2b1c2c',0,pu,{e:.008,sombra:false});papel(oval(.045,.05,.01,14),'#ffffff',.01,pu,{x:.045,y:.06,e:.004,sombra:false});papel(oval(.022,.024,.01,10),'#ffffff',.01,pu,{x:-.04,y:-.055,e:.004,sombra:false});
 const fe=papel(fita([[-.17,.02],[0,-.09],[.17,.02]],.03),'#2b1c2c',.02,g,{e:.01,sombra:false}),fz=papel(fita([[-.17,-.06],[0,.08],[.17,-.06]],.03),'#2b1c2c',.02,g,{e:.01,sombra:false});
 const pal=papel([...oval(.215,.25,.005,18,0,PI)],pele,.03,g,{e:.01,sombra:false}),so=papel(fita([[-.13,0],[0,.045],[.13,0]],.03),'#5a2838',.045,g,{y:.31,e:.012,sombra:false});
 return (modo,ox=0,oy=0,sob=[0,0],meia=0)=>{ab.visible=modo==='a';fe.visible=modo==='dorme';fz.visible=modo==='feliz';pu.position.set(ox*.06,oy*.07,.014);pal.visible=modo==='a'&&meia>0;pal.scale.y=1;pal.position.y=lerp(.22,0,meia);so.position.y=.31+sob[0];so.rotation.z=-sob[1]}}
function bocas(pai,x,y,z,s=1){const g=grupo(pai,x,y,z);g.scale.setScalar(s);const o={ri:papel(fita([[-.15,.04],[0,-.06],[.15,.05]],.024),'#4a2230',0,g,{e:.01,sombra:false}),tri:papel(fita([[-.13,-.05],[0,.035],[.13,-.05]],.024),'#4a2230',0,g,{e:.01,sombra:false})};
 const mk=(rx,ry,n)=>{const q=grupo(g);papel(oval(rx,ry,.01,24),'#4a2230',0,q,{e:.01,sombra:false});papel(oval(rx*.62,ry*.4,.02,16),'#e8798a',.011,q,{y:-ry*.45,e:.006,sombra:false});o[n]=q};mk(.085,.1,'o');mk(.17,.23,'bocejo');{const q=grupo(g);papel(liso([[-.17,.05],[0,.02],[.17,.05],[.1,-.11],[0,-.15],[-.1,-.11]],30),'#4a2230',0,q,{e:.01,sombra:false});papel(oval(.07,.04,.02,12),'#e8798a',.011,q,{y:-.085,e:.006,sombra:false});o.aberta=q}
 return m=>{for(const k in o)o[k].visible=k===m}}
// letras: exigem a fonte Lato já carregada
function letras(txt,tam,cores,esp=.86){const g=grupo(cena),c0=tela(10,10).getContext('2d'),px=200;c0.font=`900 ${px}px Lato`;const ls=[];let x=0;[...txt].forEach((ch,i)=>{const w=c0.measureText(ch).width;if(ch!==' '){const c=tela(w+110,330),k=c.getContext('2d');k.font=c0.font;k.lineJoin='round';k.strokeStyle='#fff6e0';k.lineWidth=52;k.strokeText(ch,55,235);k.strokeStyle=k.fillStyle=cores[ls.length%cores.length];k.lineWidth=16;k.strokeText(ch,55,235);k.fillText(ch,55,235);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const m=new THREE.Mesh(new THREE.PlaneGeometry(c.width/px*tam,c.height/px*tam),new THREE.MeshStandardMaterial({map:t,alphaTest:.5,roughness:1,side:2}));{const sb=new THREE.Mesh(m.geometry,new THREE.MeshBasicMaterial({map:t,color:'#000',alphaTest:.05,transparent:true,opacity:.34,depthWrite:false}));sb.position.set(.05*tam,-.07*tam,-.06);m.add(sb)}m.userData={x:(x+w/2)/px*tam,r:rr(-.07,.07),y:rr(-.05,.05)*tam};m.position.z=ls.length*.004;g.add(m);ls.push(m)}x+=w*esp+18});const W2=x/px*tam/2;ls.forEach(m=>m.userData.x-=W2);g.ls=ls;g.visible=false;return g}
function mostraLetras(g,f,a,b,x,y,z,passo=2,arco=0){g.visible=f>=a&&f<b;if(!g.visible)return;g.position.set(x,y,z);g.scale.setScalar(Math.max(.001,1-S(f,b-9,b-1)));g.ls.forEach((m,i)=>{const t=(f-a-i*passo)/16,k=mola(t),u=m.userData;m.scale.setScalar(Math.max(.001,k));m.position.x=u.x;m.position.y=u.y-arco*u.x*u.x;m.rotation.z=u.r+.02*sin(f*.07+i)-2*arco*u.x})}
const semSombra=g=>g.traverse(m=>{m.castShadow=false});
return{rnd,rr,tela,grao,mat,forma,liso,oval,papel,grupo,pilula,fita,halo,luz,olho,bocas,letras,mostraLetras,semSombra};
}
