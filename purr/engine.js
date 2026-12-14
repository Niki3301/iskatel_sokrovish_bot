// One reusable layer for the current region. Never allocate per-frame tile surfaces.
let terrain=null,terrainRegion='';
function makeTiles(g){
 const ellipse=(x,y,w,h,fill)=>{g.fillStyle=fill;g.beginPath();g.ellipse(x,y,w,h,0,0,7);g.fill()};
 for(let x=-8;x<=8;x++)for(let y=-8;y<=8;y++){let [a,b]=iso(x,y);g.fillStyle=(Math.abs(y)<=1||Math.abs(x-2)<=0&&y>=0&&y<=3)?['#cead79','#d5ba85','#d6b479'][Math.abs(x+y)%3]:(s.region==='ash'?['#75635c','#88736a','#665852','#92786a']:s.region==='ruins'?["#427d80","#57999a","#396c75","#639b9b"]:s.region==='under'?["#50485e","#665b72","#423b50","#78677d"]:s.region==='exile'?["#a49a77","#b1a383","#8d896d","#b8a98c"]:s.region==='forbidden'?["#55485f","#6e536e","#453d52","#80667a"]:s.region==='ancient'?["#a99a6e","#c1b183","#93865d","#b5a477"]:s.region==='ascended'?["#777caa","#9298c5","#656b99","#a1a5cb"]:s.region==='ice'?['#c4e0eb','#e2f0f5','#aecedc','#d2e7ee']:s.region==='ash'?['#78605a','#916d5c','#685650','#a27a62']:s.region==='city'?['#b8b2a7','#c5beb0','#aaa69e','#d1c9b9']:s.region==='valley'?['#a8a27a','#b5ad83','#969b72','#bdb58b']:s.region==='forest'?['#588c65','#639970','#538760','#70a57b']:['#659c68','#74a468','#69995c','#78a96c'])[Math.abs(x*13+y*7)%4];g.beginPath();g.moveTo(a,b-13);g.lineTo(a+25,b);g.lineTo(a,b+13);g.lineTo(a-25,b);g.closePath();g.fill();g.strokeStyle=g.fillStyle;g.lineWidth=.65;g.stroke();ground(a,b,x,y,g,ellipse);if(Math.abs(y)>1&&(x*17+y*11)%7===0)plant(a,b,x*3+y,false,g);if(Math.abs(y)>2&&(x*13+y*7)%19===0)plant(a,b,x+y,true,g);if((x*7+y*13)%11===0){ellipse(a,b,7,3,'#628b51');ellipse(a-1,b-2,5,3,'#b9bca1')}}
 for(const [x,y,t] of [[-2,-4,12],[2,-3,13],[-3,5,14],[6,-1,15],[3,6,12],[-5,6,13],[1,5,13],[-6,-2,14],[1,-7,14],[7,7,10]]){
   const [a,b]=iso(x,y);sprite(g,'scenery',t,a,b,t===15?32:t===10?43:23);
 }
 if(s.region!=='city'){
   const grove=[[-8,-4],[-7,-1],[-6,0],[-8,2],[-7,6],[-5,7],[-2,7],[0,8],[6,-8],[8,-6],[8,3],[4,8]];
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
   makeTiles(ctx);terrainRegion=s.region;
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
   if(!s||paused||s.embers.lane!==null||$('play').hidden||e.ctrlKey||e.altKey||e.metaKey||e.target.closest?.('input,textarea,select,[contenteditable]'))return;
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
