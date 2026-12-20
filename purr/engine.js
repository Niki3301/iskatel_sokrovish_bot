// One reusable layer for the current region. Never allocate per-frame tile surfaces.
let terrain=null,terrainRegion='',terrainScale=1.25;
let renderLost=false,groundKey='',groundCache=null;
function disposeGround(){
 groundKey='';
 if(groundCache){groundCache.width=0;groundCache=null}
}
function groundPass(){
 // Keep a single screen-sized copy only after the camera settles. Never freeze
 // the ocean, character layers, lighting, or interactive atlas labels.
 const width=c.width/(2*camera.k),height=c.height/(2*camera.k);
 const coastInView=(Math.abs(camera.x-450)+width+150)/50+(Math.abs(camera.y-285)+height+190)/26>=21;
 // The inland path already draws one clipped terrain image. A screen copy
 // costs memory and forces a flush with no composition left to save there.
 const canHold=coastInView&&mapEdge()===52&&zoomed&&quality!=='low'&&!driving&&!walk&&!target&&
  Math.max(Math.abs(s.x),Math.abs(s.y))<34&&c.width*c.height<=1600000;
 const key=canHold?[s.region,c.width,c.height,camera.x,camera.y,camera.k,s.x,s.y,quality,!!hdImages.get('coast')].join(':'):'';
 const steady=key&&key===groundKey&&terrainRegion===s.region;
 if(steady&&groundCache?.ready){
  g.save();g.resetTransform();g.drawImage(groundCache,0,0);g.restore();return;
 }
 if(groundCache){if(!canHold)disposeGround();else groundCache.ready=false;}
 landscape();renderTiles();coast56();groundKey=key;
 if(!steady)return;
 if(!groundCache){
  groundCache=document.createElement('canvas');
  groundCache.oncontextrestored=()=>{disposeGround();dirty=true};
 }
 if(groundCache.width!==c.width||groundCache.height!==c.height){
  groundCache.width=c.width;groundCache.height=c.height;
 }
 const ctx=groundCache.getContext('2d');
 ctx.globalCompositeOperation='copy';ctx.drawImage(c,0,0);
 groundCache.ready=true;
}
const lightSheets=new Map();
function haloSheet(key,colors){
 if(!lightSheets.has(key)){
  const img=document.createElement('canvas');img.width=img.height=192;
  const p=img.getContext('2d'),rad=p.createRadialGradient(96,96,0,96,96,96);
  for(const [at,color] of colors)rad.addColorStop(at,color);
  p.fillStyle=rad;p.fillRect(0,0,192,192);
  img.oncontextrestored=()=>{lightSheets.delete(key);dirty=true};
  lightSheets.set(key,img);
 }
 return lightSheets.get(key);
}
function clearTiles(){
 for(const tile of chunks56.values())tile.img.width=0;
 chunks56.clear();
}
function resetSurface(){
 disposeGround();petLayers.clear();clearTiles();paper56=null;terrainRegion='';miniKey56='';lightSheets.clear();
 dirty=true;
}
function visibleScenery(list){
 const w=c.width/(2*camera.k)+55,h=c.height/(2*camera.k);
 for(const o of sceneryObjects){
  if(rainEnabled76()&&rainTiles76.has(o.x+','+o.y))continue;
  if(Math.abs(450+(o.x-o.y)*25-camera.x)>w)continue;
  const dy=285+(o.x+o.y)*13-camera.y;
  if(dy>=-h-30&&dy<=h+110)list.push(o);
 }
}
// All terrain detail is sampled once per biome, independently of frame cadence.
function meadow(ctx){
 const ix=zones.indexOf(s.region);
 let seed=92731+ix*7143;
 const rnd=()=>((seed=seed*16807%2147483647)/2147483647);
 const greens=['#659557','#38674f','#b1985e','#a8a198','#735548','#bbd9ed','#377778','#4d4264','#908356','#4b3460','#a7945d','#7376ae'];
 const light=['#d4e86c','#98d97f','#ffe39a','#ffddbb','#ff9359','#ffffff','#88fcf8','#b589ff','#f9cd85','#ef96f5','#fff59e','#cbd4ff'][ix];
 const ground=greens[ix],lush=ix<3||ix===8||ix===10;
 ctx.save();ctx.beginPath();ctx.moveTo(450,64);ctx.lineTo(875,285);ctx.lineTo(450,506);ctx.lineTo(25,285);ctx.closePath();ctx.clip();
 if(!paintedLand(ctx,ix)){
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
 }
 if(ix===0)brook(ctx,rnd);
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
 g.save();g.fillStyle='#fff5bd';g.strokeStyle='#503d2e88';
 for(const [x,y] of routeSteps()){
   const [u,v]=iso(x,y);
   g.beginPath();g.ellipse(u,v,3.7,2.6,0,0,7);g.fill();g.stroke();
 }
 g.restore();
}
function makeTiles(g){
 g.save();g.translate(450,285);g.scale(landScale(),landScale());g.translate(-450,-285);
 meadow(g);g.restore();
 for(const [x,y,t] of [[-2,-4,12],[2,-3,13],[-3,5,14],[6,-1,15],[3,6,12],[-5,6,13],[1,5,13],[-6,-2,14],[1,-7,14]]){
   const [a,b]=iso(x,y);const debris=['ash','under','ice','ascended'].includes(s.region)&&[12,13].includes(t);
   sprite(g,'scenery',debris?6:t,a,b,t===15?32:t===10?43:23);
 }
 sceneryObjects=realm.geometry.props.map(([x,y,slot])=>({x,y,slot,size:slot===9?73:47}));
 if(s.region==='city')for(const [x,y] of edgeTrees())sceneryObjects.push({x,y,slot:(x+y)%3?8:9,size:71});
 if(s.region!=='city'){
   for(const [x,y] of [...realm.geometry.grove,...edgeTrees()]){
     const n=Math.abs(x*7+y);
     const slot=({ice:3,ruins:10,ash:11,under:11,ascended:2,ancient:10,exile:14,forbidden:2})[s.region]??((n+x)%3===0?1:0);
     sceneryObjects.push({x,y,slot,size:76+n%17});
   }
 }
}
let sceneryObjects=[];
function foreground(o,a,b,actors){
 // Only soften a canopy when a character is actually behind it.
 if(b<camera.y-c.height/(2*camera.k)-25||b>camera.y+c.height/(2*camera.k)+110)return;
 if(a<camera.x-c.width/(2*camera.k)-50||a>camera.x+c.width/(2*camera.k)+50)return;
 if(archWall110(o,a,b))return;
 const behind=actors.some(p=>{
   const dx=o.x-p.x,dy=o.y-p.y;
   return dx+dy>0&&dx+dy<6&&Math.abs(dx-dy)<1.55;
 });
 g.save();
 const desired=behind?(wildernessTile110(o.x,o.y)?.24:.43):1;
 const dt=clock-(o.fadeTick??clock);
 o.fadeTick=clock;
 o.opacity=reduced||o.opacity===undefined?desired:desired+(o.opacity-desired)*Math.exp(-Math.max(0,dt)/110);
 g.globalAlpha=o.opacity;
 if(!reduced&&quality!=='low'&&o.slot<4){
   g.translate(a,b);g.transform(1,0,.017*Math.sin(clock*.0016+.013*a+.021*b),1,0,0);g.translate(-a,-b);
 }
 const opening=wildernessTile110(o.x,o.y);
 // Existing solid props stay visible and anchored; only the silhouette is scaled.
 if(opening&&!o.house&&!o.lava){
   const f=o.size<50?.83:.90;
   g.translate(a,b);g.scale(f,f);g.translate(-a,-b);
   if(o.y+o.x<-2)g.globalAlpha*=.82;
 }
 if(o.house||o.lava)sceneArt(o,a,b);
 else if(cliffStamp160(o,a,b)){}
 else if(!forest581(o,a,b)&&!(o.slot===0&&hdPlant(2,a,b,o.size))&&!sprite(g,'scenery',o.slot,a,b,o.size))pine(g,a,b,.8,0);
 g.restore();
}
function renderTiles(){
 const scale=quality==='high'?1.25:quality==='low'?.625:phoneGPU64.matches?.875:1;
 if(!terrain||terrainScale!==scale){
   if(!terrain){
    terrain=document.createElement('canvas');
    terrain.addEventListener('contextrestored',resetSurface);
   }
   terrainScale=scale;
   terrain.width=2240*scale;terrain.height=1280*scale;
   terrainRegion='';
 }
 if(terrainRegion!==s.region){
   const ctx=terrain.getContext('2d');
   ctx.setTransform(scale,0,0,scale,670*scale,355*scale);
   ctx.clearRect(-670,-355,2240,1280);
   clearTiles();makeTiles(ctx);terrain581(ctx);enrich(ctx);wildernessGround110(ctx);borderArt(ctx);landmark61(ctx,s.region);if(s.region==='cradle')raidGround63(ctx);terrainRegion=s.region;
 }
 if(!overview56())drawVisible(terrain,-670,-355,scale);
}
const STEP_MS=380,keys=new Map();
let nextStep=0,quality='auto';
const directions={KeyW:[0,-1],ArrowUp:[0,-1],KeyS:[0,1],ArrowDown:[0,1],KeyA:[-1,0],ArrowLeft:[-1,0],KeyD:[1,0],ArrowRight:[1,0]};
function releaseKeys(){keys.clear();freeGoal=null;releaseStick()}
function cancelStep(){
 releaseKeys();target=null;walk=null;driving=running=false;nextStep=0;
 if(s&&visual){visual.x=exactX(s);visual.y=exactY(s);routeState()}
 dirty=true;
}
function beginStep({dx,dy}){
 const now=performance.now();
 if(now<nextStep||walk||s.embers.lane!==null)return false;
 const tx=s.x+dx,ty=s.y+dy;
 if(solid(s.region,tx,ty)||Math.abs(tx)>mapEdge()||Math.abs(ty)>mapEdge())return false;
 const p=pose(now);
 p.dir=dx-dy<0?-1:1;
 nextStep=now+STEP_MS;
 driving=running=false;walk={x:p.x,y:p.y,tx,ty,at:now};
 dirty=true;
 return true;
}
// The map uses two skew axes. Keep the physical cursor separate from quest cells.
const exactX=v=>(v.x*1000+(v.sx||0))/1000,exactY=v=>(v.y*1000+(v.sy||0))/1000;
let driving=false,lastDrive=0,freeGoal=null,running=false,gaitTime=0;
function screenVector(x,y,speed=1){
 const a=x/25+y/13,b=y/13-x/25,d=Math.hypot(a,b)||1;
 return [speed*a/d,speed*b/d];
}
function sweepPoint(x,y,dx,dy){
 const clear=(a,b)=>Math.max(Math.abs(a),Math.abs(b))<=mapEdge()*1000&&!solid(s.region,Math.round(a/1000),Math.round(b/1000));
 for(let i=1;i<=20;i++){
   const u=x+Math.floor(dx*i/20)-Math.floor(dx*(i-1)/20);
   const v=y+Math.floor(dy*i/20)-Math.floor(dy*(i-1)/20);
   if(clear(u,y)&&clear(x,v)&&clear(u,v)){x=u;y=v}
   else if(clear(u,y))x=u;
   else if(clear(x,v))y=v;
 }
 return [x,y];
}
function analogMove(v,a){
 const [x,y]=sweepPoint(Math.round(exactX(v)*1000),Math.round(exactY(v)*1000),a.dx,a.dy);
 const i=Math.round(x/1000),j=Math.round(y/1000);
 return {x:i,y:j,sx:x-i*1000,sy:y-j*1000};
}
function keyboardStep(){
 if(!s||walk||paused||!s.hp||s.embers.lane!==null||$('play').hidden)return;
 if(!driving){lastDrive=performance.now();driving=true}
 dirty=true;
}
function driveFrame(now){
 running=false;
 if(!driving||!visual||walk)return;
 const dt=Math.max(0,Math.min(75,now-lastDrive));lastDrive=now;
 if(!s.hp||paused||s.moon||s.echo||document.querySelector('dialog[open]')||$('play').hidden)releaseKeys();
 let dx=0,dy=0;
 if(keys.has('Stick'))[dx,dy]=stickVector;
 else if(keys.size){
   for(const d of keys.values()){dx+=d[0];dy+=d[1]}
   [dx,dy]=screenVector(dx,dy);
 }else if(freeGoal){
   dx=freeGoal.x-visual.x;dy=freeGoal.y-visual.y;
   const d=Math.max(Math.hypot(dx,dy),dt/STEP_MS,.001);dx/=d;dy/=d;
 }
 const ox=Math.round(exactX(s)*1000),oy=Math.round(exactY(s)*1000);
 let x=Math.round(visual.x*1000),y=Math.round(visual.y*1000);
 const [u,v]=sweepPoint(x,y,Math.round(dx*dt*1000/STEP_MS),Math.round(dy*dt*1000/STEP_MS));
 if(freeGoal&&dt>1&&u===x&&v===y)freeGoal=null;
 const gap=Math.hypot(u-ox,v-oy);
 if(gap<=1000||busy&&gap<=1250){
   if(u!==x||v!==y){
     if(Math.abs(u-x-v+y)>1)visual.dir=u-x<v-y?-1:1;
     running=true;gaitTime+=Math.hypot(u-x,v-y)*STEP_MS/1000;
     visual.x=u/1000;visual.y=v/1000;x=u;y=v;
   }
 }
 if(freeGoal&&Math.hypot(freeGoal.x-visual.x,freeGoal.y-visual.y)<.002)freeGoal=null;
 if(busy||now<nextStep)return;
 const distance=Math.hypot(x-ox,y-oy);
 if(!distance){
   if(!keys.size&&!freeGoal)driving=false;
   return;
 }
 if(distance<780&&(keys.size||freeGoal)&&running)return;
 const r=Math.min(1,1000/distance);
 act({kind:'move',analog:true,dx:Math.trunc((x-ox)*r),dy:Math.trunc((y-oy)*r)});
}
function manualTap(x,y){
 const v=pose(performance.now()),d=Math.hypot(x-v.x,y-v.y);
 if(!s.hp||walk||Math.max(Math.abs(x),Math.abs(y))>mapEdge())return false;
 // Follow straight sight lines; delegate obstructed routes to the existing planner.
 const count=Math.ceil(d*16);
 for(let i=1;i<=count;i++){
   const a=v.x+(x-v.x)*i/count,b=v.y+(y-v.y)*i/count;
   if([-.045,.045].some(q=>[-.045,.045].some(w=>solid(s.region,Math.round(a+q),Math.round(b+w)))))return false;
 }
 target=null;freeGoal={x,y};keyboardStep();routeState();return true;
}
function setupEngine(){
 c.addEventListener('contextlost',()=>{renderLost=true});
 c.addEventListener('contextrestored',()=>{renderLost=false;resetSurface()});
 addEventListener('pageshow',e=>{if(e.persisted)resetSurface()});
 document.addEventListener('visibilitychange',()=>{
   if(document.hidden){disposeGround();clearTiles();paper56=null;petLayers.clear()}
   else dirty=true;
 });
 setupCoast56();
 characterPack.setup();
 sheet('scenery');sheet('hero');sheet('actors');
 try{quality=localStorage.getItem('purr.quality')||'auto'}catch{}
 $('quality').value=quality;
 document.body.classList.toggle('saving',quality==='low');
 $('quality').onchange=e=>{
   quality=e.target.value;resetSurface();
   document.body.classList.toggle('saving',quality==='low');
   try{localStorage.setItem('purr.quality',quality)}catch{}
   dirty=true;
 };
 addEventListener('keydown',e=>{
   if(!s||s.moon||s.echo||$('huntBook').open||$('quickChat').open||$('archive').open||$('boutique').open||paused||s.embers.lane!==null||$('play').hidden||e.ctrlKey||e.altKey||e.metaKey||e.target.closest?.('input,textarea,select,[contenteditable]'))return;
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
       if(foe?.o.enemy==='raid')openRaid63();
       else if(foe)act(foe.o.optional?{kind:'challenge'}:{kind:'attack',target:foe.o.enemy});
     }
     return;
   }
   const d=directions[e.code];
   if(!d)return;
   e.preventDefault();if(e.repeat)return;
   releaseStick();target=freeGoal=null;keys.set(e.code,d);keyboardStep();
 });
 addEventListener('keyup',e=>keys.delete(e.code));
 addEventListener('blur',()=>{releaseKeys();target=null;routeState()});
 document.addEventListener('contextmenu',e=>{if(!e.target.closest?.('input,textarea'))e.preventDefault()});
 document.addEventListener('dragstart',e=>e.preventDefault());
}
// Four-minute fronts rotate by region; transition at weather boundaries instead
// of flashing. Presentation follows server time, not the device's timezone.
const fronts60={cradle:'rain',forest:'rain',valley:'mist',city:'rain',ash:'ash',ice:'snow',
 ruins:'mist',under:'ash',exile:'mist',forbidden:'ash',ancient:'mist',ascended:'snow'};
function worldLook60(zone,seconds){
 const index=Math.max(0,zones.indexOf(zone));
 const turn=((seconds+index*41)%540+540)%540;
 const soft=value=>{const x=Math.max(0,Math.min(1,value));return x*x*(3-2*x)};
 const strength=soft((turn-155)/25)*soft((385-turn)/30);
 const phase=seconds/1440*Math.PI*2;
 const night=(1+Math.cos(phase))*.5;
 return {kind:fronts60[zone]??'mist',strength,night,dusk:Math.abs(Math.sin(phase))**8};
}
function lamp60(x,y,r,kind,power){
 if(power<.015||Math.abs(x-camera.x)>c.width/(2*camera.k)+r||Math.abs(y-camera.y)>c.height/(2*camera.k)+r)return;
 const colors={ember:['#ffda88b8','#ff962848','#db681600'],moon:['#9cc8ffb0','#749bff3a','#285dff00'],
              fire:['#ff6c62c0','#f454254a','#f1251600'],ice:['#b8ffffcb','#52b2e948','#498dff00'],storm:['#e8c1ffc0','#a265ee55','#693ffd00']};
 const [hot,mid,cold]=colors[kind];
 const img=haloSheet('lamp60-'+kind,[[0,hot],[.34,mid],[1,cold]]);
 g.globalAlpha=power;g.drawImage(img,x-r,y-r,2*r,2*r);g.globalAlpha=1;
}
function weather(){
 const {kind,strength,night,dusk}=worldLook60(s.region,now58());
 const left=camera.x-c.width/(2*camera.k),top=camera.y-c.height/(2*camera.k);
 const width=c.width/camera.k,height=c.height/camera.k;
 g.save();
 // These full-screen color passes covered the same rectangular pixels.
 // Pre-compose their source-over colors to preserve dusk while writing once.
 const focus=hearthFocus160();
 const shade=(.055+.23*night+.06*strength)*(1-.59*focus);
 const tint=classicArt?0:22/255, glow=dusk>.05?.13*dusk*(1-.65*strength):0;
 const base=shade*(1-tint)*(1-glow),mid=tint*(1-glow),alpha=base+mid+glow;
 const accent=tint?Number('0x'+palette61(s.region)[6].slice(1)):0;
 const color=(x,y,z)=>Math.round((x*base+y*mid+z*glow)/alpha);
 g.fillStyle='rgba('+color(16,accent>>16,255)+','+color(26,accent>>8&255,154)+','+color(70,accent&255,99)+','+alpha+')';
 g.fillRect(left,top,width,height);
 glade(night,kind==='rain'&&strength>.18);valleyMist(night,kind==='mist'&&strength>.24);
 const t=reduced?0:clock;
 g.globalCompositeOperation='screen';
 const [x,y]=iso(0,0);
 lamp60(x,y-12,96+Math.sin(t*.013)*4,['ice','ascended','ruins'].includes(s.region)?'moon':'ember',(.34+.42*night)*(1-.69*focus)*(s.region==='cradle'&&zoomed?1-.40*wildernessView110(visual):1));
 if(s.camp?.bonded&&lightChoice('pet')===fluff&&petFollow&&quality!=='low'&&clock-petFollow.at<120)
   lamp60(petFollow.x,petFollow.y,37,'ember',.16+.2*night);
 const age=magic60?clock-magic60.at:Infinity;
 if(age>=0&&age<620){
   const fx=Math.max(0,1-age/620),r=30+36*(reduced?0:1-fx);
   lamp60(magic60.x,magic60.y-17,r,magic60.element,.8*fx);
   if(!reduced){
     g.globalAlpha=fx*.7;g.strokeStyle={fire:'#ff9c6a',ice:'#a6f9ff',storm:'#ddacff'}[magic60.element];
     g.lineWidth=1.6;g.beginPath();g.ellipse(magic60.x,magic60.y-3,r*.72,r*.28,0,0,Math.PI*2);g.stroke();
   }
 }
 g.restore();
 if(quality==='low'||reduced||strength<.02||kind==='mist')return;
 g.save();g.globalAlpha=strength*.75;
 const n=quality==='high'?65:32;
 if(kind==='rain'){
   g.strokeStyle='#cbe9ffb2';g.lineWidth=.85;g.beginPath();
   for(let i=0;i<n;i++){
     const x=left-10+((i*.618+t*.00015)%1)*(width+22),y=top-13+((i*.419+t*.00074)%1)*(height+22);
     g.moveTo(x,y);g.lineTo(x-3,y-10);
   }
   g.stroke();
 }else for(let i=0;i<n/2;i++){
   const x=left+((i*.618+t*.000026)%1)*width,y=top+((i*.419+t*(kind==='snow'?.00011:.000051))%1)*height;
   ellipse(x+Math.sin(i+t*.0015)*6,kind==='snow'?y:2*top+height-y,1+i%3*.25,1.35,kind==='snow'?'#f4fcff':'#ffb25b');
 }
 g.restore();
}
let magic60=null;
function spell60(a,old,v){
 const element=v.element;
 if(old.region!==v.region)magic60=null;
 if(!['fire','ice','storm'].includes(element)||!['attack','challenge','rune','wild_charge','wild_sweep'].includes(a.kind))return;
 const foe=v.pack.find(m=>m.id===a.foe),[x,y]=iso(foe?.x??v.x,foe?.y??v.y);
 magic60={x,y,element,at:performance.now()};dirty=true;
}

const wallMaps=new Map();
function solid(zone,x,y){
 const rain=rainSolid76(zone,x,y);if(rain!==null)return rain;
 if(mapEdge()>21&&Math.max(Math.abs(x),Math.abs(y))>21)return '~rmtw#'.includes(cell56(x,y,zone));
 if(!wallMaps.has(zone)){
   const {props,houses,grove}=realm.geometry;
   const tiles=[...props,...edgeTrees(),...(zone==='city'?[]:grove),...(['ash','city'].includes(zone)?houses:[])];
   wallMaps.set(zone,new Set(tiles.map(([i,j])=>i+','+j)));
 }
 return wallMaps.get(zone).has(x+','+y);
}
// The preview and actual steps always use the same path. A tap on scenery
// ends at the closest accessible edge, preferring the shorter walk.
let lastRoute;
function routeSteps(){
 const gate=[s.rain?.gate,s.rain?.dam82?.revision,s.rain?.ward120?.state].join('/');
 const key=[s.region,s.x,s.y,target.x,target.y,gate].join(':');
 if(lastRoute?.key===key)return lastRoute.steps;
 if(lastRoute?.zone===s.region&&lastRoute.gate===gate&&lastRoute.x===target.x&&lastRoute.y===target.y&&
    lastRoute.steps[0]?.[0]===s.x&&lastRoute.steps[0]?.[1]===s.y){
   lastRoute.key=key;lastRoute.steps.shift();return lastRoute.steps;
 }
 const queue=[[s.x,s.y,null]],seen=new Set([s.x+','+s.y]);
 let best,score=Infinity;
 for(const node of queue){
   const [x,y]=node,dx=target.x-x,dy=target.y-y,d=Math.abs(dx)+Math.abs(dy);
   if(d<score){best=node;score=d}
   if(!d)break;
   const horizontal=dx<0?[[-1,0],[1,0]]:[[1,0],[-1,0]];
   const vertical=dy<0?[[0,-1],[0,1]]:[[0,1],[0,-1]];
   for(const [i,j] of Math.abs(dx)>=Math.abs(dy)?horizontal.concat(vertical):vertical.concat(horizontal)){
     const a=x+i,b=y+j,id=a+','+b;
     if(Math.max(Math.abs(a),Math.abs(b))>mapEdge()||seen.has(id)||solid(s.region,a,b))continue;
     seen.add(id);queue.push([a,b,node]);
   }
 }
 const steps=[];
 for(let n=best;n?.[2];n=n[2])steps.push([n[0],n[1]]);
 lastRoute={key,gate,zone:s.region,x:target.x,y:target.y,steps:steps.reverse()};
 return steps;
}
