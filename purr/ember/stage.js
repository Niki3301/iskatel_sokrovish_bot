// Feet stay on their interaction tile. Offsets are local to the render pass.
const eyes53=[[37,77,109],[297,332,102],null,[809,844,105],[1064,1101,105],[1318,1355,106],
 [41,76,356],[296,332,360],[547,585,358],[799,838,353],[1054,1092,355],[1319,1356,359],
 [34,73,609],[291,327,604],[543,585,607],[800,837,611],[1055,1093,609],[1314,1349,612],
 [41,81,864],[290,330,864],[544,580,867],[799,837,863],[1065,1102,864],[1310,1350,869]];
let spokenAt53=-5000;
function resident53(ctx,id,size,close=false,talking=false,portrait=false,mood=0,spoken=spokenAt53,proximity=Number(close),speechBlend=null){
 const src=hdAsset('cast');if(!src)return false;
 const still=reduced||(!portrait&&!zoomed&&quality!=='high');
 const t=still?0:clock/1000,phase=t*2.7+id*4.6;
 const speech=talking&&!still&&clock-spoken<1320;
 const sway=still?0:Math.sin(phase),voice=speechBlend??Number(speech);
 const breath=sway*2.35-proximity*3.1-voice*Math.abs(Math.sin(t*13))*4;
 const sx=id%6*192,sy=Math.floor(id/6)*192;
 ctx.save();ctx.scale(size/256,size/256);ctx.translate(-128,-248);
 // Disjoint bands with shared boundaries keep the cloak joined to the paws.
 const line=151+breath;
 const draw=(u,v,w,h,x,y,a,b)=>ctx.drawImage(src,sx+u*.75,sy+v*.75,w*.75,h*.75,x,y,a,b);
 const tail=still?0:Math.sin(phase*1.21)*9;
 draw(0,0,184,151,0,breath,184,151);
 draw(0,151,184,105,0,line,184,248-line+8);
 for(let i=0;i<3;i++){
   const off=tail*(i+1)/3,lift=breath+off;
   draw(184+i*24,0,24,256,184+i*24,lift,24,256-lift*.45);
 }
 const eyes=eyes53[id],blink=(t+id*1.394)%(3.3+id%4*.43);
 if(eyes&&!still){
   const y=eyes[2]%256+breath;
   if(mood&&!still){
     const browLift=mood>0?-4:3;
     ctx.strokeStyle='#513229';ctx.lineWidth=2.8;ctx.lineCap='round';
     eyes.slice(0,2).forEach((col,j)=>{
       const x=col%256;ctx.beginPath();ctx.moveTo(x-7,y-14-browLift*(j?1:-1));
       ctx.quadraticCurveTo(x,y-18-browLift,x+8,y-14);ctx.stroke();
     });
   }
   for(let j=0;j<2;j++){
     const x=eyes[j]%256;
     if(blink<.14){
       ctx.fillStyle=id===3||id===7||id===16||id===20?'#453445':'#ca895a';
       ctx.beginPath();ctx.ellipse(x,y,j?15:7,14,0,0,7);ctx.fill();
       ctx.strokeStyle='#321e28';ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(x-(j?14:7),y);ctx.quadraticCurveTo(x,y+8,x+(j?14:7),y-1);ctx.stroke();
     }else if(close)ellipseOn(ctx,x-2,y-5,3.8,4,'#fffada');
   }
   if(voice>0&&eyes&&!still)ellipseOn(ctx,eyes[0]%256+11,y+22,4.4*voice,voice*(2+Math.abs(Math.sin(t*16))*4),'#55242b');
 }
 ctx.restore();return true;
}
const residentFacing160=new Map();
function villager53(o,x,y,slot,size){
 const id=o.actor??slot,near=closeTo(o.x,o.y);
 const talk=!$('dialogue').hidden&&+$('dialogue').dataset.actor===id;
 const tx=visual.x-o.x,ty=visual.y-o.y,delta=(tx-ty)*25;
 const proximity=easeMotion160((2.3-Math.hypot(tx,ty))/1.45);
 const rhythm=clock*.00147+id*1.618,clear=reduced?0:1-proximity;
 const dx=Math.sin(rhythm)*2.5*clear,dy=-Math.abs(Math.sin(rhythm*1.9))*.75*clear;
 const key=s.region+'/'+id;
 let facing=residentFacing160.get(key)??(delta>0?-1:1);
 if(delta>18)facing=-1;else if(delta< -18)facing=1;
 residentFacing160.set(key,facing);
 const voice=!reduced&&talk?easeMotion160((clock-spokenAt53)/110)*easeMotion160((1320-(clock-spokenAt53))/220):0;
 g.save();g.translate(dx,dy);g.scale(facing,1);
 if(!reduced)g.rotate(-.021*Math.sin(rhythm*.89)*proximity);
 const trust=s.ties?.[String(id)]||0;
 const mood=near?(trust>=2?1:trust<0?-1:0):0;
 const ok=resident53(g,id,size,near,talk,false,mood,spokenAt53,proximity,voice);
 g.restore();return ok;
}
let lastFace53=-1000;
function paintFace53(el,actor,mood=0,spoken=spokenAt53){
 let face=el.querySelector('canvas');
 if(!face){
   face=document.createElement('canvas');face.width=face.height=128;
   face.setAttribute('aria-hidden','true');el.appendChild(face);el.classList.add('speaking53');
   face.dataset.started=String(clock);
 }else if(face.width!==128){face.width=face.height=128;el.classList.add('speaking53')}else if(reduced)return;
 const ctx=face.getContext('2d');ctx.clearRect(0,0,128,128);
 ctx.save();ctx.translate(88,190);resident53(ctx,actor,202,true,true,true,mood,spoken??Number(face.dataset.started));ctx.restore();
}
function dialogue53(){
 if(clock-lastFace53<65)return;
 const pane=$('dialogue'),chapter=$('huntBook').open?$('huntBody').querySelector('[data-witness-face]'):null;
 const portraitInWorld=pane.hidden?null:pane.querySelector('.portrait,.villager');
 if((!portraitInWorld&&!chapter)||!hdAsset('cast'))return;
 lastFace53=clock;
 if(chapter)paintFace53(chapter,0,Number(chapter.dataset.witnessFace),null);
 else if(pane.dataset.actor==='0'&&$('characterLook').value==='painted')exchange160(pane,portraitInWorld);
 else paintFace53(portraitInWorld,Number(pane.dataset.actor));
}
// Median paw baseline per row, shared by base frames and motion subframes.
const pawLine=[.97,.90,.88,.93,.92,.93,.88,.94,.91,.90,.93,.91,.86,.93,.89,.93];
function creature53(index,size,moving,attack,alert,phase=null){
 const key='abcd'[index>>2],row=index%4;
 const t=clock/1000+index*.389;
 const beat=reduced?0:attack>0?4+3*attack:alert?4+.42*Math.sin(t*12):
   moving?(phase===null?(t*9.5)%8:phase*8):1-Math.cos(t*(2+index%4*.31));
 const step=Math.round(beat*4)%32,sub=step%4,col=step>>2;
 // Do not interleave HD subframes with fallback art on a slow connection.
 if(!hdAsset(key))return false;
 const mid=sub&&zoomed&&hdAsset('motion_'+key);
 g.save();
 if(!reduced){
   const a=Math.sin(t*(3+index%3));
   if([3,5,10,13,15].includes(index))g.translate(0,-4-a*3);
   if(moving)g.translate(0,-Math.abs(Math.sin(beat*Math.PI/4))*3);
   if(attack)g.rotate(-attack*(.06+.025*(index%4)));
   if(alert)g.translate(Math.sin(t*30)*.65,0);
   g.scale(1-a*.012,1+a*.024);
 }
 if(mid)g.drawImage(mid,96*col+1,96*(row+(sub-1)*4)+1,94,94,-size/2,-size*pawLine[index],size,size);
 const ok=!!mid||hdFrame(g,key,row,col,0,0,size,pawLine[index]);
 g.restore();return ok;
}
function burst53(x,y,age,critical,dead,spared){
 if(reduced||quality==='low'||age<0||age>380)return;
 const t=age/380;
 g.save();g.translate(x,y-23);g.globalAlpha=(1-t)*.92;
 const count=critical?14:dead?10:6;
 for(let i=0;i<count;i++){
   const a=i*2.4,r=(5+Math.sqrt(t)*(critical?33:22))*(1-i%3*.16);
   g.fillStyle=spared?'#9cffe2':i%2?'#ffbf63':'#fff9c9';
   g.save();g.translate(Math.cos(a)*r,Math.sin(a)*r+14*t*t-(dead?t*30:0));g.rotate(a+t);
   g.fillRect(-3,-.9,critical?8:5,1.8);g.restore();
 }
 if(dead&&impact.coins53>0)sprite(g,'gilded',6,0,12-t*34,16+9*t);
 g.restore();
}
function breeze53(){
 if(reduced||quality==='low'||!zoomed||classicArt||Math.abs(camera.x-450)>c.width/2/camera.k+510||Math.abs(camera.y-285)>c.height/2/camera.k+490)return;
 const t=clock/1000,region=realm.zones.indexOf(s.region);
 const [x,y]=iso(0,0);
 g.save();
 habitat53(t,region);
 const color=['#ffdc63','#90ffe2','#fa9557','#ffdb95','#ff6229','#92dcff','#5fe3ea','#c597ff','#fa9c60','#d37afa','#eec165','#a4aaff'][region]||'#ffcb66';
 const glow=g.createRadialGradient(x-43,y-8,3,x-43,y-8,61+4*Math.sin(t*7));
 glow.addColorStop(0,'#ffb74c51');glow.addColorStop(1,'#ff8b1500');g.fillStyle=glow;g.fillRect(x-110,y-75,135,135);
 for(let i=0;i<6;i++){
   const a=t*.5+i*7.1,b=t*1.8+i*12;
   const u=x+Math.sin(a)*49+(i%3-1)*129,v=y+Math.cos(b)*9+Math.sin(a*.84)*85-28;
   if(region===0||region===1||region===10){
     g.save();g.translate(u,v);g.rotate(Math.sin(a)*.75);
     const wing=.7+Math.abs(Math.sin(b*5))*2.7;
     for(let j of [-1,1]){ellipseOn(g,j*wing,0,wing,2.4,j===1?color:'#fff3ae');ellipseOn(g,j*wing*.7,2,wing*.67,1.5,color)}
     g.restore();
   }else{g.globalAlpha=.6+.35*Math.cos(b);ellipseOn(g,u,v,1.8,1.8,color)}
 }
 g.restore();
}
function pulse53(id,ms){
 if(reduced||quality==='low')return;
 const el=$('combat_'+id);if(!el)return;
 el.style.setProperty('--recharge',ms+'ms');el.classList.remove('recover53');
 void el.offsetWidth;el.classList.add('recover53');
}

// Short ambient loops run in terrain space, behind names and combat telegraphs.
function habitat53(t,region){
 if(region===0){
   g.save();g.translate(450,285);g.scale(landScale(),landScale());g.translate(-450,-285);
   for(let j=0;j<4;j++){
     const phase=(t*.42+j*.23)%1;
     g.globalAlpha=.78*Math.sin(phase*Math.PI);
     g.strokeStyle='#cbfff6';g.lineWidth=.85;g.beginPath();
     g.ellipse(398-j*9,342+j*3,1+phase*10,1+phase*3,0,.2,5.2);g.stroke();
   }
   g.restore();
 }
 if([0,1,2,6,8,10].includes(region)){
   const flight=(t+region*3)%23;
   if(flight<8)for(let i=0;i<3;i++){
     g.save();g.translate(110+flight*83-i*22,205+flight*18+i*17);
     g.scale(1,Math.cos(t*10+i)*.72);
     g.fillStyle='#19263d9a';g.beginPath();g.moveTo(-12,-7);
     g.quadraticCurveTo(-3,-6,0,-1);g.quadraticCurveTo(3,-7,11,-7);
     g.quadraticCurveTo(3,-2,0,3);g.closePath();g.fill();g.restore();
   }
 }
}
function bossSign53(slot,size,alert){
 if(reduced||quality==='low'||classicArt)return;
 const t=clock/1000;
 const hue=[96,23,190,166,277,242,42,55,327,18,40,290,11,205,256,300][slot];
 g.save();g.scale(1,.35);g.rotate(t*(slot%2?1:-1)*.84);
 const count=3+slot%4;
 g.fillStyle='hsla('+hue+',90%,71%,'+(alert?.96:.63)+')';
 for(let i=0;i<count;i++){
   g.rotate(2*Math.PI/count);g.save();g.translate(size*(alert?.53:.4)+Math.sin(t*4+i)*3,0);
   g.beginPath();g.moveTo(-4,0);g.lineTo(0,-4);g.lineTo(5,0);g.lineTo(0,4);g.closePath();g.fill();g.restore();
 }
 g.restore();
}

// Use the four painted expressions instead of covering them with the old cast thumbnail.
const foxFace160=new Image(),catFace160=new Image();
foxFace160.src='ember/liska-voice/portrait.webp';
catFace160.src='ember/gilded.webp';
function exchange160(pane,el){
 if(!foxFace160.naturalWidth||!catFace160.naturalWidth)return;
 el.classList.remove('speaking53');
 let face=el.querySelector('canvas');
 if(!face){
   face=document.createElement('canvas');face.width=face.height=192;
   face.setAttribute('aria-hidden','true');el.append(face);
 }
 if(face.width!==192)face.width=face.height=192;
 const t=Math.max(0,clock-spokenAt53),still=reduced||document.documentElement.classList.contains('purr-motion-calm');
 const mood=pane.dataset.liskaFace;
 const start=mood==='warn'?1:mood==='warm'?2:0;
 const syllable=still||t>1560?0:Math.pow(Math.sin(t*.015),4)*Math.sin(Math.PI*t/1560);
 const ctx=face.getContext('2d');
 ctx.clearRect(0,0,192,192);
 function layer(i,opacity){
   ctx.globalAlpha=opacity;
   ctx.drawImage(foxFace160,i%2*224,(i>>1)*224,224,224,0,0,192,192);
 }
 layer(start,1);
 if(syllable>0)layer(3,syllable*.84);
 if(!still&&start===1&&t>1400)layer(0,.84*easeMotion160((t-1400)/620));
 const avatar=$('avatar');
 let icon=avatar.querySelector('.listener160');
 if(!icon){
   icon=document.createElement('canvas');icon.className='listener160';
   icon.width=icon.height=192;icon.setAttribute('aria-hidden','true');avatar.append(icon);
 }
 const c=icon.getContext('2d');
 c.clearRect(0,0,192,192);c.save();c.translate(96,96);
 const attention=still?1:easeMotion160(t/380);
 c.rotate(-.08*attention+(still?0:.032*Math.sin(t*.003)));
 c.scale(1.09,1.09);c.translate(-96,-96);
 c.drawImage(catFace160,192,384,192,192,0,0,192,192);
 // Match the HUD medal's eye centers and muzzle in its native pixel space.
 const blink=still?0:Math.max(0,1-Math.abs((t+2200)%3400-3100)/135);
 c.lineCap='round';
 if(mood!=='warm'){
   const fur=c.createRadialGradient(122,112,5,122,112,23);
   fur.addColorStop(0,'#ffdea2');fur.addColorStop(.68,'#ffe7b0');fur.addColorStop(1,'#ffe7b000');
   c.fillStyle=fur;c.fillRect(100,102,46,34);
   c.strokeStyle='#59241b';c.lineWidth=3;c.beginPath();c.moveTo(115,110);c.quadraticCurveTo(124,106,135,105);c.stroke();
 }
 for(const [x,y,r,d] of [[88,88,18,1],[142,76,13,-1]]){
   c.save();c.translate(x,y);c.rotate(-.24);
   if(blink>.1){
     c.fillStyle='#ed9b42';c.beginPath();c.ellipse(0,-r*(1-blink),r+1,r*blink,0,0,7);c.fill();
     c.strokeStyle='#522516';c.lineWidth=4;c.beginPath();c.moveTo(-r,0);c.quadraticCurveTo(0,9*blink,r,0);c.stroke();
   }
   c.strokeStyle='#883916';c.lineWidth=5;c.beginPath();
   c.moveTo(-r*.8,-r-6+d*attention*4);c.quadraticCurveTo(0,-r-12,r*.8,-r-6-d*attention*4);c.stroke();
   c.restore();
 }
 c.restore();
}
