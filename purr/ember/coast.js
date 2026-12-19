// The server exports the same terrain it uses for continuous and grid navigation.
const cell56=(x,y,z=s.region)=>shores56[z]?.[y+52]?.[x+52]??'~';
let focus56=null,props56=[],zone56='',miniKey56='',paper56=null,atlas56Ready=false,found56=-1;
function overview56(){
 if(mapEdge()!==52||zoomed)return false;
 return camera.k*c.clientWidth/c.width<.32||(c.width/camera.k/sw+3)*(c.height/camera.k/sh+3)>48;
}
function sea56(){
 const frost=['ice','ascended'].includes(s.region),ash=['ash','under'].includes(s.region);
 const left=camera.x-c.width/(camera.k*2),top=camera.y-c.height/(camera.k*2);
 const w=c.width/camera.k,h=c.height/camera.k;
 if(zoomed&&(Math.abs(camera.x-450)+w/2)/50+(Math.abs(camera.y-285)+h/2)/26<20)return;
 const tint=g.createLinearGradient(0,top,0,top+h);
 tint.addColorStop(0,ash?'#1f131e':frost?'#254568':'#102938');
 tint.addColorStop(.52,ash?'#943829':frost?'#78b4d8':'#317f80');
 tint.addColorStop(1,ash?'#281420':'#0a1c30');
 g.fillStyle=tint;g.fillRect(left,top,w,h);
 // Draw reflected sky only onto the sea layer, before opaque land tiles.
 if(quality!=='low'){
   const {night,dusk,strength}=worldLook60(s.region,now58());
   const [sunX]=iso(0,0);
   const beam=g.createLinearGradient(sunX-155,0,sunX+155,0);
   const color=dusk>.35?'#ffd19d':night>.56?'#a1beff':'#c3ffff';
   beam.addColorStop(0,color+'00');beam.addColorStop(.5,color+'80');beam.addColorStop(1,color+'00');
   g.save();g.fillStyle=beam;g.globalCompositeOperation='screen';
   const n=quality==='high'?18:10;
   for(let i=0;i<n;i++){
     const p=(i+.5)/n;
     g.globalAlpha=(.1+p*.2)*(1-.6*strength);
     g.fillRect(sunX-155+Math.sin(i*3+(reduced?0:clock*.0015))*11,top+p*h,310,.9+p*2.7);
   }
   g.restore();
 }

 if(zoomed&&Math.max(Math.abs(s.x),Math.abs(s.y))<34)return;
 g.save();g.lineWidth=.85/camera.k;g.strokeStyle='#a1f4ef40';g.beginPath();
 for(let i=0;i<320;i++){
  const t=reduced?0:clock*.001,a=left+w*((i*113%331)/331),b=top+h*((i*73%317)/317);
  g.moveTo(a,b);g.lineTo(a+(6+5*Math.sin(i+t))/camera.k,b);
 }
 g.stroke();g.restore();
}
const chunks56=new Map(),sw=400,sh=260;
function setupCoast56(){
 $('mini56').oncontextrestored=()=>{miniKey56='';dirty=true};
 const lens=$('lens56');
 const align=()=>{
  const tools=$('tools'),mini=$('compass56');
  mini.style.top=(tools.offsetTop+tools.offsetHeight+6)+'px';
  mini.style.right=Math.max(4,$('scene').clientWidth-tools.offsetLeft-tools.offsetWidth-4)+'px';
 };
 new ResizeObserver(align).observe($('tools'));
 addEventListener('resize',align);
 function zoomBy(f){
  if(zoomed)changeZoom();
  const k=c.width/c.clientWidth;
  focus56={x:camera.x,y:camera.y,k:Math.min(3,Math.max(.18,camera.k/k*f))};
  dirty=true;
 }
 lens.children[0].onclick=()=>zoomBy(.71);
 lens.children[1].onclick=()=>{if(!zoomed)changeZoom()};
 lens.children[2].onclick=()=>zoomBy(1.41);
 $('compass56').onclick=()=>{changeZoom();if(!zoomed)releaseKeys()};
 c.addEventListener('wheel',e=>{
  if(!s||mapEdge()<52||s.moon||paused||s.echo||s.embers.lane!==null)return;
  e.preventDefault();zoomBy(e.deltaY<0?1.25:.8);
 },{passive:false});
 let drag;
 c.addEventListener('pointerdown',e=>{
  if(zoomed||mapEdge()<52||!e.isPrimary||paused||s.echo||s.moon||s.embers.lane!==null)return;
  e.stopImmediatePropagation();c.setPointerCapture(e.pointerId);
  drag={id:e.pointerId,x:e.clientX,y:e.clientY,a:camera.x,b:camera.y,k:camera.k*c.clientWidth/c.width};
 },true);
 c.addEventListener('pointermove',e=>{
  if(!drag||drag.id!==e.pointerId)return;
  const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
  if(Math.hypot(dx,dy)<6&&!drag.moved)return;
  drag.moved=true;
  focus56={x:Math.min(2650,Math.max(-1750,drag.a-dx/drag.k)),y:Math.min(1485,Math.max(-915,drag.b-dy/drag.k)),k:drag.k};
  dirty=true;
 },true);
 c.addEventListener('pointercancel',()=>drag=null);
 c.addEventListener('pointerup',e=>{
  if(drag?.id!==e.pointerId)return;
  const tap=!drag.moved;drag=null;
  if(tap&&!zoomed){mapPress(e);if(target||freeGoal)changeZoom()}
 },true);
}
function chart56(){
 const on=mapEdge()===52&&s.embers.lane===null&&!s.echo&&!s.moon&&!$('play').hidden;
 $('compass56').hidden=!on;$('lens56').hidden=!on||zoomed;
 if(!on)return;
 if(zone56!==s.region){zone56=s.region;focus56=null;found56=-1;clearTiles();paper56=null}
 if(!zoomed){
  camera=focus56?{...focus56,k:focus56.k*c.width/c.clientWidth}:{x:450,y:285,k:Math.min(c.width/4080,c.height/2400)};
 }
 const data=s.chart?.[s.region];if(!data)return;
 const key=[s.region,s.x,s.y,data.seen.length,data.found.length].join();
 if(miniKey56===key)return;
 miniKey56=key;
 if(found56>=0&&data.found.length>found56)streakNotice(s.events.at(-1));
 found56=data.found.length;
 const m=$('mini56').getContext('2d'),seen=new Set(data.seen);
 m.fillStyle='#081928';m.fillRect(0,0,160,160);
 m.save();m.translate(80,80);m.rotate(Math.PI/4);m.scale(1.36,1.36);
 for(const id of seen){
  const u=(id%16)*8-60,v=Math.floor(id/16)*8-60;
  for(let i=u;i<u+8;i++)for(let j=v;j<v+8;j++){
   const k=cell56(i,j);
   m.fillStyle=({r:'#35afda','~':'#144964',m:'#98929a',t:'#276355','-':'#f9d79c',h:'#ffcb67',a:'#b6adff'})[k]||'#5f987d';
   m.fillRect(i,j,1.5,1.5);
  }
 }
 for(const [x,y] of [[36,0],[0,36],[-30,0],[0,-31],[0,0]]){
  m.fillStyle=x<0||y<0?'#abacff':'#ffd78b';m.fillRect(x-2,y-2,4,4);
 }
 m.beginPath();m.arc(s.x,s.y,4,0,7);m.fillStyle='white';m.fill();m.lineWidth=1.6;m.strokeStyle='#121b3b';m.stroke();m.restore();
}
function diamond56(p,x,y,w=26,h=14){
 p.moveTo(x-w,y);p.lineTo(x,y-h);p.lineTo(x+w,y);p.lineTo(x,y+h);p.closePath();
}
function atlas56(ctx,id,x,y,size,anchor=.89){
 const img=hdAsset('coast');
 if(!img)return sprite(ctx,'scenery',[8,6,6,6,7,9,0,8,10][id],x,y,size);
 const [x0,x1]=[[1,415],[420,836],[843,1252]][id%3];
 const [y0,y1]=[[1,391],[407,786],[805,1242]][Math.floor(id/3)];
 ctx.drawImage(img,x0,y0,x1-x0,y1-y0,x-size*.5,y-size*anchor,size,size);
}
function coastProp56(o,x,y){
 const inside=Math.abs(o.x-s.x)<=1&&Math.abs(o.y-s.y)<=1;
 if(o.id===0&&inside)return;
 g.save();
 const [hx,hy]=iso(visual.x,visual.y);
 if(y>hy&&y-hy<o.size*.96&&Math.abs(hx-x)<o.size*.49)g.globalAlpha=.23;
 if(o.id===1&&cell56(s.x,s.y)!=='m'&&Math.hypot(o.x-s.x,o.y-s.y)<3)g.globalAlpha=.38;
 if(o.id===3&&!reduced){
  for(let n=0;n<9;n++)ellipse(x+Math.sin(n*7+clock*.002)*29,y-5-(clock*.034+n*6)%20,3,2,'#cfffff88');
 }
 if(!shore581(o,x,y))atlas56(g,o.id,x,y,o.size,o.id===0?.81:.87);
 g.restore();
}
function bake56(u,v){
 const img=document.createElement('canvas');img.width=sw+2;img.height=sh+2;
 const p=img.getContext('2d'),land=new Path2D(),stream=new Path2D(),road=new Path2D(),stone=new Path2D();
 const [stain,rock,path,waterHigh,waterLow,gravel,accent,flora]=palette61(s.region);
 const props=[],bridges=[],decor=[],banks=[];
 const ox=u*sw-1,oy=v*sh-1;
 p.translate(-ox,-oy);
 const x0=Math.floor((ox-450)/50+(oy-285)/26),y0=Math.floor((oy-285)/26-(ox-450)/50);
 for(let x=x0-3;x<=x0+22;x++)for(let y=y0-11;y<=y0+13;y++){
  const k=cell56(x,y);if(k==='~'||k===' ')continue;
  const [a,b]=iso(x,y),seed=Math.abs(x*109+y*47+x*y);
  if(a<ox-28||a>ox+sw+30||b<oy-17||b>oy+sh+18)continue;
  if(k==='r'||k==='=')diamond56(stream,a,b,28,15);
  else diamond56(land,a,b);
  if(k==='-')diamond56(road,a,b);
  if('mcsa'.includes(k))diamond56(stone,a,b);
  if(k==='=')bridges.push([a,b]);
  if(k==='r'){
   for(const side of [-1,1])if(!'r=~'.includes(cell56(x+side,y))){
    banks.push([a+side*14,b+side*7,seed]);
   }
  }
  if(k==='.'&&seed%3===0)decor.push([a,b,seed]);
  if(a<ox+1||a>=ox+sw+1||b<oy+1||b>=oy+sh+1)continue;
  const spec={h:[0,218],f:[5,122],w:[3,139],t:[6,83+seed%25],a:[2,112],s:[8,61],m:[1,87]};
  if(spec[k]&&(k!=='m'||seed%4===0)){
   const [id,size]=spec[k];props.push({x,y,id,size,coast:true});
  }
 }
 p.lineJoin='round';
 p.strokeStyle=waterHigh+'aa';p.lineWidth=11;p.stroke(land);
 p.strokeStyle=rock;p.lineWidth=6;p.stroke(land);
 p.save();p.clip(land);
 // Reuse a continuous patch of the region's painted ground; avoid a surface the size of the whole continent.
 p.save();p.translate(ox+1+(u%2?sw:0),oy+1+(v%2?sh:0));p.scale(u%2?-1:1,v%2?-1:1);
 const ratio=terrainScale/1.25;
 p.drawImage(terrain,1130*ratio,325*ratio,487*ratio,255*ratio,-1,-1,sw+2,sh+2);p.restore();
 p.fillStyle=stain+'58';p.fillRect(ox,oy,sw+2,sh+2);
 p.fillStyle=rock+'bc';p.fill(stone);
 p.strokeStyle=rock+'68';p.lineWidth=8;p.stroke(road);
 p.fillStyle=path+'c4';p.fill(road);
 p.save();p.clip(road);
 for(let i=0;i<460;i++){
   const x=ox+i*83%sw,y=oy+i*151%sh;
   ellipseOn(p,x,y,2+i%4,1+i%2,i%3?rock+'52':gravel+'91');
 }
 p.restore();
 for(const [a,b,n] of decor){
  // n is divisible by three here. Use the quotient to vary foliage.
  const variant=n/3;
  if(variant%5===0&&understory(p,a,b,Math.floor(variant/5),18+n%6))continue;
  sprite(p,'scenery',flora[variant%3],a,b,12+n%14);
 }
 p.restore();
 p.strokeStyle=waterLow;p.lineWidth=7;p.stroke(stream);
 p.strokeStyle=accent+'8c';p.lineWidth=3;p.stroke(stream);
 const water=p.createLinearGradient(0,oy,0,oy+sh);
 water.addColorStop(0,waterHigh);water.addColorStop(1,waterLow);
 p.fillStyle=water;p.fill(stream);
 p.save();p.clip(stream);p.fillStyle=gravel+'75';
 for(let i=0;i<190;i++)p.fillRect(ox+i*61%sw,oy+i*117%sh,10+i%6,1);
 p.restore();
 for(const [a,b,n] of banks){
  for(let j=0;j<4;j++)sprite(p,'scenery',(n+j)%3===0?6:12,a-9+j*6,b+6-j*3,11+(j+n)%10,.6);
 }
 for(const [a,b] of bridges){
  p.save();p.translate(a,b);p.transform(1,.52,-1,.52,0,0);
  p.fillStyle='#583b29';p.fillRect(-13,-13,26,26);
  for(let j=-12;j<13;j+=5){p.fillStyle=j%2?'#e7b56f':'#bd854f';p.fillRect(j,-12,4,24)}
  p.restore();
 }
 for(const [a,b] of bridges)for(const d of [-1,1]){
  const x=a+12*d,y=b-6*d;
  p.fillStyle='#563726';p.fillRect(x-2,y-9,4,11);
  p.fillStyle='#ffd38e';p.fillRect(x-2,y-10,4,2);
 }
 return {img,props};
}
function coast56(){
 props56=[];
 if(mapEdge()!==52)return;
 const width=c.width/2/camera.k,height=c.height/2/camera.k;
 const low=overview56();
 if(low){
  if(!atlas56Ready&&hdAsset("coast")){paper56=null;atlas56Ready=true}
  if(!paper56){
   const img=paper56=document.createElement('canvas');img.width=1500;img.height=800;
   img.oncontextrestored=()=>{paper56=null;dirty=true};
   const p=img.getContext('2d');p.translate(750,400);p.scale(.28,.28);p.translate(-450,-285);
   const places=[];
   const shades=['#689255','#316344','#a69559','#817b69','#7b4732','#b7d5e5','#317f73','#453d66','#987849','#4b3766','#978055','#6865a3'];
   const ground=shades[zones.indexOf(s.region)];
   for(let x=-52;x<=52;x++)for(let y=-52;y<=52;y++){
    const k=cell56(x,y);if(k==='~')continue;
    const [a,b]=iso(x,y);
    p.fillStyle=({r:'#39aace',m:'#858189',t:'#294945','-':'#d7ad64',h:'#e99f61',a:'#a89bf4'})[k]||ground;
    if('hfwats'.includes(k)||k==='m'&&(x+y)%3===0)places.push([a,b,k]);
    p.beginPath();diamond56(p,a,b,28,16);p.fill();
   }
   for(const [a,b,k] of places.sort((a,b)=>a[1]-b[1])){
    const id={h:0,m:1,a:2,w:3,f:5,t:6,s:8}[k];
    atlas56(p,id,a,b,k==='h'?225:k==='f'?145:91);
   }
   for(let j=0;j<3200;j++){
    const a=137*j%4800-1950,b=17*j%2260-845;
    p.fillStyle=j%2?'#ffeb9c30':'#152b4c38';p.fillRect(a,b,13,5);
   }
  }
  g.drawImage(paper56,450-750/.28,285-400/.28,1500/.28,800/.28);
  drawVisible(terrain,-670,-355,terrainScale);
 }else{
  const cache=chunks56;
  if((Math.abs(camera.x-450)+width+150)/50+(Math.abs(camera.y-285)+height+190)/26<21)return;
  for(let i=Math.floor((camera.x-width-135)/sw);i<=Math.floor((camera.x+width+135)/sw);i++){
   for(let j=Math.floor((camera.y-height-100)/sh);j<=Math.floor((camera.y+height+190)/sh);j++){
    if((Math.abs((i+.5)*sw-450)+sw/2)/50+(Math.abs((j+.5)*sh-285)+sh/2)/26<21)continue;
    const key=i+':'+j;
    let tile=cache.get(key);
    if(!tile){
     tile=bake56(i,j);
     tile.img.oncontextrestored=()=>{if(cache.get(key)===tile){cache.delete(key);disposeGround();dirty=true}};
     const limit=Math.max(quality==='low'?14:24, (Math.ceil((width*2+270)/sw)+1)*(Math.ceil((height*2+290)/sh)+1));
     while(cache.size>=limit){
      const oldest=cache.keys().next().value;cache.get(oldest).img.width=0;cache.delete(oldest);
     }
    }
    cache.delete(key);cache.set(key,tile);
    const x=i*sw,y=j*sh;
    g.drawImage(tile.img,1,1,sw,sh,x,y,sw+.45,sh+.45);props56.push(...tile.props);
   }
  }
  for(const o of props56)if(o.id===0&&Math.abs(s.x-o.x)<=1&&Math.abs(s.y-o.y)<=1){
   const [x,y]=iso(o.x,o.y);if(classicArt||!stamp581(g,goods581,o.x===39?12:o.y===39?13:14,x,y,182,.69))atlas56(g,7,x,y,205,.74);
  }
 }
 if(!zoomed){
  const scale=c.width/c.clientWidth/camera.k;
  g.save();g.textAlign='center';g.font='600 12px system-ui';
  for(const [label,x,y] of [['Мельницы',36,0],['Застава',0,36],['Грот',-30,0],['Перевал',0,-31]]){
   const [a,v]=iso(x,y),b=v+(low?Math.sign(v-285)*scale*33:0);g.save();g.translate(a,b);g.scale(scale,scale);
   const w=g.measureText(label).width+14;
   g.fillStyle='#111f31f2';g.beginPath();g.roundRect(-w/2,-11,w,23,9);g.fill();
   g.fillStyle='#ffdc93';g.fillText(label,0,4);g.restore();
   points.push({o:{x,y},a,b,rect:[a-w/2*scale,b-11*scale,a+w/2*scale,b+12*scale]});
  }
  g.restore();
 }
}
