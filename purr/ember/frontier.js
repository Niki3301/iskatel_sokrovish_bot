// Map space stays in original world coordinates. Portals and existing saves don't move.
const mapEdge=()=>s?.frontier?.edge??(s?.frontier?12:8);
const landScale=()=> (Math.min(21,mapEdge())*2+1)/17;
let apparitionAt=-1e5,openingAt=null,packMotionUntil=0;
function edgeTrees(){
 const list=[...(s?.frontier?.walls||[])];
 if(mapEdge()>=12)for(const edge of [-12,-9,9,12])for(const a of [-10,-7,-4,4,7,10])
   list.push([edge,a],[a,edge]);
 return list;
}
function borderArt(ctx){
 rangeTerrain(ctx);
 if(!s.frontier)return;
 const cold=['ice','ascended'].includes(s.region),ash=['ash','under','forbidden'].includes(s.region);
 // Small patches of flowers and stone among the trees. One bake per area.
 for(let i=0;i<164;i++){
   const k=i%2?-1:1,far=k*(8.4+(i*61%39)/10),near=(i*89%235)/10-11.7;
   const [x,y]=i%4<2?iso(near,far):iso(far,near);
   sprite(ctx,'scenery',ash?14:cold?6:[12,13,14,13][i%4],x,y,10+i%15);
 }
 for(const o of sceneryObjects){
   const [x,y]=iso(o.x,o.y);
   ctx.save();ctx.translate(x,y);ctx.scale(1,.43);
   const r=o.size*.47,d=ctx.createRadialGradient(-5,0,1,-5,0,r);
   d.addColorStop(0,'#06152488');d.addColorStop(1,'#0e201400');
   ctx.fillStyle=d;ctx.fillRect(-5-r,-r,2*r,2*r);ctx.restore();
 }
}
function memoryStones(){
 if(!s.frontier)return;
 const seen=s.remnants[s.region]||[];
 s.frontier.stones.forEach(([u,v],i)=>{
   const [x,y]=iso(u,v);
   if(Math.abs(x-camera.x)>c.width/2/camera.k+60||Math.abs(y-camera.y)>c.height/2/camera.k+90)return;
   g.save();g.translate(x,y);const t=reduced?0:clock*.002+i;
   const lit=!seen.includes(i);
   ellipse(0,0,26,10,lit?'#4ef8ef77':'#10103666');
   sprite(g,'scenery',10,0,0,52);
   if(lit){
     g.globalCompositeOperation='lighter';
     const halo=g.createRadialGradient(0,-29,1,0,-29,37);
     halo.addColorStop(0,'#86fffac9');halo.addColorStop(1,'#247fff00');
     g.fillStyle=halo;g.fillRect(-37,-66,74,74);
     for(let j=0;j<7;j++)ellipse(Math.sin(t+j*2)*16,-(j*7+t*9)%51,1.3,1.3,'#96fffc');
     g.strokeStyle='#e2ffff';g.lineWidth=1.5;g.beginPath();g.ellipse(0,-30+3*Math.sin(t),8,12,.4,0,7);g.stroke();
   }
   g.restore();
 });
}
function memoryMenu(box,v){
 const f=v.frontier;if(!f)return;
 const seen=v.remnants[v.region]||[];
 info(box,'След прошлой жизни · '+seen.length+'/4','strong');
 info(box,'Каждый камень усиливает оглушение от блока и уворота против стаи. За все четыре — ещё 2 эссенции и возврат 5 энергии при защите.','small');
 for(const line of f.lines)info(box,'«'+line+'»','p');
 for(const [i,[x,y]] of f.stones.entries()){
   if(!seen.includes(i))regionButton(box,['Сосновый мыс','За порталом','Дальний берег','Тихий обрыв'][i]+' · '+(Math.abs(v.x-x)+Math.abs(v.y-y))+' кл.',()=>trailTo(x,y));
 }
}
function eclipse(){
 const opening=s.first_night==='danger';
 if(!opening){openingAt=null;return}
 if(!zoomed)return;
 const [x,y]=iso(0,0);
 if(openingAt===null)openingAt=clock;
 g.save();g.translate(x,y);
 const shade=g.createRadialGradient(5,-25,28,5,-25,185);
 shade.addColorStop(0,'#400c5108');shade.addColorStop(.63,'#20104b89');shade.addColorStop(1,'#090d2ddd');
 g.fillStyle=shade;g.fillRect(-c.width/camera.k,-c.height/camera.k,2*c.width/camera.k,2*c.height/camera.k);
 const t=reduced?0:clock*.001;
 g.scale(1,.46);g.rotate(-t*.5);g.lineWidth=1.6;
 for(let j=0;j<9;j++){
   g.rotate(Math.PI*2/9);g.strokeStyle=j?'#b4a1f2ba':'#fff4af';
   g.beginPath();g.arc(0,0,82,.05,.62);g.stroke();
   g.beginPath();g.moveTo(76,0);g.lineTo(85,-3);g.lineTo(97,0);g.lineTo(85,3);g.closePath();g.stroke();
 }
 g.restore();
}
function previousLife(){
 const age=clock-apparitionAt;
 if(age<0||age>1350)return;
 const [x,y]=iso(visual.x,visual.y);
 const a=age/1350,dir=impact?.foe&&s.pack.find(m=>m.id===impact.foe);
 const facing=dir&&dir.x-dir.y<s.x-s.y?-1:1;
 g.save();g.translate(x,y);g.scale(facing,1);
 const f=reduced?1:Math.min(1,age/380);
 const lift=reduced?0:22*Math.sin(Math.PI*f);
 g.translate(-41*f,-lift-18*f);
 g.globalAlpha=Math.min(.91,3*(1-a));g.globalCompositeOperation='lighter';
 const halo=g.createRadialGradient(0,-30,1,0,-30,48);
 halo.addColorStop(0,'#4eeafcbb');halo.addColorStop(1,'#1775f600');
 g.fillStyle=halo;g.fillRect(-48,-78,96,96);
 g.globalCompositeOperation='source-over';g.globalAlpha*=.87;g.filter='hue-rotate(155deg) saturate(.92) brightness(1.26)';
 sprite(g,'hero',reduced?0:12+Math.min(3,Math.floor(f*4)),0,0,73);
 g.filter='none';
 g.strokeStyle='#9affff';g.lineWidth=2;
 g.beginPath();g.ellipse(2,-66,14,4,-.14,0,7);g.stroke();g.restore();
}
function runBeast(slot,size,phase,attack,alert){
 const species=({8:8,9:9,10:14,11:8,13:1,14:2})[slot];
 if(hdBeast(species,size,phase<1,attack,alert,phase))return true;
 if(slot===13||slot===14){
   const cats=sheet('mid_felines');if(!cats)return false;
   const beat=reduced?3:attack>0?Math.round(4+3*attack):phase<1?(Math.floor(phase*16)+4)%8:alert?4:3;
   const index=beat+(slot===14?8:0);
   // Align toes to ground through compression and extension.
   const ground=[226,255,262,261,570,565,564,525,828,849,865,861,1183,1173,1172,1134][index];
   const scale=size/313.5;
   g.drawImage(cats,index%4*192,Math.floor(index/4)*192,192,192,-size/2,2-(ground-Math.floor(index/4)*313.5)*scale,size,size);
   return true;
 }
 const img=sheet('strides');
 if(!img)return false;
 const row=({8:0,9:1,10:2,11:3})[slot];if(row===undefined)return false;
 const moving=phase<1&&!reduced;
 const beat=reduced?2:attack>0?Math.round(6+2*attack)%8:moving?Math.floor(phase*16)%8:alert?5:6;
 const frame=beat>>1;
 // Rows in the illustration have different baselines, especially the boar.
 const left=[0,325,632,947,1254],top=[62,340,692,962],base=[263,569,886,1197];
 const h=base[row]-top[row],w=left[frame+1]-left[frame];
 const height=size*h/310;
 if(beat%2&&sheet('mid_strides')){
   g.drawImage(sheet('mid_strides'),frame*144,row*144,144,144,-size*.5,3-height,size,height);
   return true;
 }
 g.drawImage(img,left[frame]+2,top[row],w-4,h,-size*.5,3-height,size,height);
 return true;
}
// Restrict the large backing surfaces to visible pixels plus a bilinear sampling margin.
function drawVisible(img,x,y,density,scale=1){
 const cx=450+(camera.x-450)/scale,cy=285+(camera.y-285)/scale;
 const w=c.width/(2*camera.k*scale)+2,h=c.height/(2*camera.k*scale)+2;
 const l=Math.max(0,Math.floor((cx-w-x)*density)),r=Math.min(img.width,Math.ceil((cx+w-x)*density));
 const t=Math.max(0,Math.floor((cy-h-y)*density)),b=Math.min(img.height,Math.ceil((cy+h-y)*density));
 if(r>l&&b>t)g.drawImage(img,l,t,r-l,b-t,x+l/density,y+t/density,(r-l)/density,(b-t)/density);
}

// Visual-only actor tracks. The server endpoints/speeds of rules and hit timing
// are untouched; this uses the same monotonic clock as the canvas frame.
function motionSeed160(id){
 let h=0;
 for(const c of String(id))h=(Math.imul(31,h)+c.charCodeAt(0))|0;
 return (h>>>0)%997/997;
}
const unitMotion160=n=>Math.max(0,Math.min(1,n));
function easeMotion160(n){const u=unitMotion160(n);return u*u*(3-2*u)}
function readMotion160(p,now){
 const t=unitMotion160((now-p.at)/p.duration),t2=t*t,t3=t2*t;
 const u=-2*t3+3*t2+p.tangent*(t3-2*t2+t);
 const rate=t>=1?0:Math.max(0,(-6*t2+6*t+p.tangent*(3*t2-4*t+1))/p.duration);
 return {x:p.x+p.dx*u,y:p.y+p.dy*u,vx:p.dx*rate,vy:p.dy*rate,
         distance:p.distance+p.length*u,moving:t<1,dir:p.dir};
}
function retargetMotion160(prev,from,to,now,duration,dir,maxJump){
 const length=Math.hypot(to.x-from.x,to.y-from.y);
 if(!length||length>maxJump)return null;
 const latest=prev?readMotion160(prev,now):{x:from.x,y:from.y,vx:0,vy:0,distance:0};
 const dx=to.x-latest.x,dy=to.y-latest.y,d2=dx*dx+dy*dy;
 if(d2<.000001)return null;
 // Preserve incoming velocity along the next path, never move backwards or
 // overshoot when a patrol turns or a fresh server snapshot arrives early.
 const tangent=Math.max(0,Math.min(1.7,(latest.vx*dx+latest.vy*dy)*duration/d2));
 return {x:latest.x,y:latest.y,dx,dy,length:Math.sqrt(d2),at:now,duration,dir,
         tangent,distance:latest.distance};
}
function gaitMotion160(snapshot,seed,stride){
 if(!snapshot?.moving)return {phase:1,strength:0};
 const phase=(snapshot.distance/stride+seed*.173)%1;
 const strength=unitMotion160(Math.hypot(snapshot.vx,snapshot.vy)*890);
 return {phase,strength};
}
function separationMotion160(dx,dy,limit,amount){
 const weight=(1-easeMotion160(Math.abs(dx)/limit))*(1-easeMotion160(Math.abs(dy)/limit));
 return Math.tanh(dx/8)*weight*amount;
}
