// One reusable layer for the current region. Never allocate per-frame tile surfaces.
let terrain=null,terrainRegion='';
// All terrain detail is sampled once per biome, independently of frame cadence.
function meadow(ctx){
 const ix=zones.indexOf(s.region);
 let seed=92731+ix*7143;
 const rnd=()=>((seed=seed*16807%2147483647)/2147483647);
 const greens=['#659557','#38674f','#b1985e','#a8a198','#735548','#bbd9ed','#377778','#4d4264','#908356','#4b3460','#a7945d','#7376ae'];
 const light=['#d4e86c','#98d97f','#ffe39a','#ffddbb','#ff9359','#ffffff','#88fcf8','#b589ff','#f9cd85','#ef96f5','#fff59e','#cbd4ff'][ix];
 const ground=greens[ix],lush=ix<3||ix===8||ix===10;
 ctx.save();ctx.beginPath();ctx.moveTo(450,64);ctx.lineTo(875,285);ctx.lineTo(450,506);ctx.lineTo(25,285);ctx.closePath();ctx.clip();
 ctx.fillStyle=ground;ctx.fillRect(20,60,860,450);
 for(let n=0;n<240;n++){
   const x=rnd()*850+25,y=64+rnd()*440,r=20+rnd()*90;
   const a=ctx.createRadialGradient(x,y,0,x,y,r);
   a.addColorStop(0,n%3?'#152a344f':light+'85');a.addColorStop(1,ground+'00');
   ctx.fillStyle=a;ctx.fillRect(x-r,y-r,2*r,2*r);
 }
 // Curving track with a soft verge, side paths to the camp and the village.
 ctx.save();ctx.translate(450,285);ctx.scale(1,.52);ctx.lineCap='round';
 for(const [size,color] of [[87,'#3e291624'],[78,'#55382047'],[72,'#b79062'],[66,ix===5?'#dce8eb':ix===3?'#c8b4a1':'#c7a26e'],[47,'#ffe0a34a']]){
   ctx.lineWidth=size;ctx.strokeStyle=color;
   ctx.beginPath();ctx.moveTo(-235,-235);ctx.bezierCurveTo(-119,-90,-65,-98,0,0);
   ctx.bezierCurveTo(73,99,118,96,235,235);ctx.stroke();
   ctx.lineWidth=size*.52;ctx.beginPath();ctx.moveTo(24,28);ctx.quadraticCurveTo(18,80,-32,117);ctx.stroke();
 }
 ctx.restore();
 for(let i=0;i<8100;i++){
   const x=25+rnd()*850,y=64+rnd()*442;
   if(Math.abs(x-450)/425+Math.abs(y-285)/221>1)continue;
   const dx=x-450,dy=(y-285)/.52;
   const road=Math.abs(dy-dx+13*Math.sin(dx*.026))<50||Math.abs(dx+(dy-80)*.65-6)<31&&dy>24&&dy<128;
   ctx.fillStyle=(road?['#fff1bd52','#714b2e30']:['#101e3436',light+'60'])[i%2];
   const w=1+rnd()*3;
   ctx.beginPath();ctx.ellipse(x,y,w,w*.38,0,0,7);ctx.fill();
   if(road||i%4)continue;
   if(lush){
     ctx.strokeStyle=i%8?'#284e32aa':light+'ad';ctx.lineWidth=.78;ctx.beginPath();
     for(let j=-1;j<=1;j++){ctx.moveTo(x,y);ctx.lineTo(x+j*2+rnd(),y-2-rnd()*3)}
     ctx.stroke();
   }
   if(i%44===0&&ix!==3)sprite(ctx,'scenery',lush?13:14,x,y,8+rnd()*12);
 }
 if(ix===0){
   ctx.save();ctx.lineCap='round';
   for(const [width,color] of [[26,'#1c322266'],[22,'#bea469'],[17,'#265959'],[14,'#438e84'],[9,'#66b8a2']]){
     ctx.beginPath();ctx.moveTo(407,344);ctx.bezierCurveTo(365,368,330,322,311,363);
     ctx.bezierCurveTo(299,386,280,369,247,406);
     ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();
   }
   for(const [u,v] of [[400,347],[374,352],[353,345],[328,347],[311,360],[302,370],[283,379],[261,393]]){
     ctx.fillStyle='#d3ffff95';ctx.fillRect(u-4,v,8,1.3);
     sprite(ctx,'scenery',14,u-3,v-8,10+rnd()*7);
   }
   for(let i=0;i<5;i++){
     ctx.fillStyle='#684333';ctx.fillRect(313+i*6,331,5.7,30);
     ctx.fillStyle='#ba8547';ctx.fillRect(313+i*6,332,4.7,26);
   }
   ctx.restore();
 }
 for(const [tx,ty] of [[0,0],[8,0],[-8,0],[-5,-5],[0,8]]){
   const [x,y]=iso(tx,ty);
   const a=ctx.createRadialGradient(x,y,0,x,y,52);
   a.addColorStop(0,tx?'#54f5fc7d':'#ffcb5eb0');a.addColorStop(1,'#fef8c800');
   ctx.fillStyle=a;ctx.fillRect(x-52,y-52,104,104);
 }
 ctx.restore();
}
function trail(){
 if(!target||!visual)return;
 let {x,y}=s;
 g.save();g.fillStyle='#fff5bd';g.strokeStyle='#503d2e88';
 for(let n=0;n<32&&(x!==target.x||y!==target.y);n++){
   const dx=target.x-x,dy=target.y-y;
   if(Math.abs(dx)>=Math.abs(dy))x+=Math.sign(dx);else y+=Math.sign(dy);
   const [u,v]=iso(x,y);
   g.beginPath();g.ellipse(u,v,3.7,2.6,0,0,7);g.fill();g.stroke();
 }
 g.restore();
}
function makeTiles(g){
 meadow(g);
 for(const [x,y,t] of [[-2,-4,12],[2,-3,13],[-3,5,14],[6,-1,15],[3,6,12],[-5,6,13],[1,5,13],[-6,-2,14],[1,-7,14],[7,7,10]]){
   const [a,b]=iso(x,y);sprite(g,'scenery',t,a,b,t===15?32:t===10?43:23);
 }
 if(s.region!=='city'){
   const grove=[[-8,-4],[-7,-5],[-6,-7],[-3,-7],[3,-7],[6,-6],[-7,4],[5,7],[-7,-1],[-6,-4],[-8,2],[-7,6],[-5,7],[-2,7],[-1,8],[6,-8],[8,-6],[8,3],[4,8]];
   for(const [x,y] of grove){const [a,b]=iso(x,y);const n=Math.abs(x*7+y);
   const variation=({ice:3,ruins:10,ash:11,under:11,ascended:2,ancient:10,exile:14,forbidden:2})[s.region]??(n%3===0?1:0);
   if(!sprite(g,'scenery',variation,a,b,76+n%17))pine(g,a,b,.74+n%5*.06,0)}
 }
}
function renderTiles(){
 if(!terrain){
   terrain=document.createElement('canvas');
   terrain.width=1800;terrain.height=1200;
 }
 if(terrainRegion!==s.region){
   const ctx=terrain.getContext('2d');
   ctx.setTransform(2,0,0,2,0,0);
   ctx.clearRect(0,0,900,600);
   makeTiles(ctx);enrich(ctx);terrainRegion=s.region;
 }
 g.drawImage(terrain,0,0,900,600);
}
const STEP_MS=380,keys=new Map();
let nextStep=0,quality='auto';
const directions={KeyW:[0,-1],ArrowUp:[0,-1],KeyS:[0,1],ArrowDown:[0,1],KeyA:[-1,0],ArrowLeft:[-1,0],KeyD:[1,0],ArrowRight:[1,0]};
function releaseKeys(){keys.clear()}
function cancelStep(){
 releaseKeys();target=null;walk=null;nextStep=0;
 if(s&&visual){visual.x=s.x;visual.y=s.y;routeState()}
 dirty=true;
}
function beginStep({dx,dy}){
 const now=performance.now();
 if(now<nextStep||walk||s.embers.lane!==null)return false;
 const tx=s.x+dx,ty=s.y+dy;
 if(Math.abs(tx)>8||Math.abs(ty)>8)return false;
 const p=pose(now);
 p.dir=dx-dy<0?-1:1;
 nextStep=now+STEP_MS;
 walk={x:s.x,y:s.y,tx,ty,at:now};
 dirty=true;
 return true;
}
function keyboardStep(){
 if(!keys.size||!s||busy||walk||paused||performance.now()<nextStep)return;
 const [dx,dy]=Array.from(keys.values()).at(-1);
 if(Math.abs(s.x+dx)>8||Math.abs(s.y+dy)>8){releaseKeys();return}
 act({kind:'move',dx,dy});
}
function setupEngine(){
 try{quality=localStorage.getItem('purr.quality')||'auto'}catch{}
 $('quality').value=quality;
 $('quality').onchange=e=>{
   quality=e.target.value;
   try{localStorage.setItem('purr.quality',quality)}catch{}
   dirty=true;
 };
 addEventListener('keydown',e=>{
   if(!s||s.moon||s.echo||$('boutique').open||paused||s.embers.lane!==null||$('play').hidden||e.ctrlKey||e.altKey||e.metaKey||e.target.closest?.('input,textarea,select,[contenteditable]'))return;
   const foeWild=nearestWild();
   if(foeWild&&!packSafe(s)&&!e.repeat&&['KeyQ','KeyF','Space'].includes(e.code)&&!e.target.closest('button')){
     e.preventDefault();wildAction(foeWild,e.code==='KeyQ'?'dodge':e.code==='KeyF'?'block':'strike');return;
   }
   if(e.code==='KeyQ'&&!e.repeat&&!busy&&!walk&&!s.guard&&!s.dodge&&s.hp&&s.energy>=(s.skills.includes('shadow')?12:18)&&points.some(p=>p.o.wolf&&p.o.enemy!=='raid'&&!p.o.dying&&closeTo(p.o.x,p.o.y))){
     e.preventDefault();act({kind:'dodge'});return;
   }
   if(e.code==='Space'&&!e.target.closest?.('button')){
     e.preventDefault();
     if(!e.repeat&&!busy&&!walk&&performance.now()-attackAt>300){
       const foe=points.find(p=>p.o.wolf&&!p.o.dying&&Math.abs(p.o.x-s.x)+Math.abs(p.o.y-s.y)<=1);
       if(foe)act(foe.o.optional?{kind:'challenge'}:foe.o.enemy==='raid'?{kind:'raid_attack'}:{kind:'attack',target:foe.o.enemy});
     }
     return;
   }
   const d=directions[e.code];
   if(!d)return;
   e.preventDefault();if(e.repeat)return;
   target=null;keys.set(e.code,d);keyboardStep();
 });
 addEventListener('keyup',e=>keys.delete(e.code));
 addEventListener('blur',()=>{releaseKeys();target=null;routeState()});
 document.addEventListener('contextmenu',e=>{if(!e.target.closest?.('input,textarea'))e.preventDefault()});
 document.addEventListener('dragstart',e=>e.preventDefault());
}
function weather(){
 const minutes=(Date.now()/60000)%24;
 const night=(1+Math.cos(minutes*Math.PI/12))*.5;
 g.fillStyle='rgba(20,27,83,'+(.29*night)+')';
 g.fillRect(camera.x-c.width/(2*camera.k),camera.y-c.height/(2*camera.k),c.width/camera.k,c.height/camera.k);
 if(quality==='low'||reduced)return;
 const rainy=['forest','valley','cradle','city'].includes(s.region)&&Math.floor(Date.now()/180000)%3===1;
 if(rainy){
   g.beginPath();g.strokeStyle='#cbe9ff7a';g.lineWidth=.85;
   for(let i=0;i<60;i++){
     let x=(i*67+clock*.065)%920,y=(i*89+clock*.29)%600;g.moveTo(x,y);g.lineTo(x-3,y-10);
   }
   g.stroke();
 }
 if(s.region==='ash'||s.region==='under'){
   for(let i=0;i<25;i++)ellipse((i*153+clock*.01)%900,540-(i*79+clock*.04)%520,1.3,1.7,'#ffb25bcc');
 }
}
