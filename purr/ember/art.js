const art=new Map(),audioBank=new Map();
function sheet(id){
 if(!art.has(id)&&!textureJobs.has(id))requestSheet(id,img=>{
  art.set(id,img);
  if(id==='scenery')shoreline=null;
  if(id===nature581||id===goods581){disposeGround();clearTiles();terrainRegion='';paper56=null}
  if(['scenery','meadow','biomes','understory'].includes(id))terrainRegion='';
 });
 const image=art.get(id);
 return image?.complete&&image.naturalWidth?image:null;
}
function sprite(ctx,id,slot,x,y,size,anchor=.89){
 const img=sheet(id);if(!img)return false;
 const w=img.naturalWidth/4,h=img.naturalHeight/4,dx=slot%4,dy=Math.floor(slot/4);
 if(id==='actors'){
   const edges=[0,.25,.49,.705,1];
   ctx.drawImage(img,dx*w+2,edges[dy]*img.height+1,w-4,(edges[dy+1]-edges[dy])*img.height-2,x-size*.5,y-size*anchor,size,size);return true;
 }
 ctx.drawImage(img,dx*w+2,dy*h+2,w-4,h-4,x-size*.5,y-size*anchor,size,size);
 return true;
}
function sceneArt(o,x,y,v){
 if(o.wild)return drawWild(o,x,y);
 if(o.home){
   if(s.village?.levels.house)sprite(g,'scenery',8,x-65,y-10,52+s.village.levels.house*9);
   x-=43;y+=7;
   if(!understory(g,x-29,y+6,0,31))hdPlant(3,x-26,y+6,21);
   if(!hdPlant(1,x,y,45)&&!loopArt('campfire_loop',x,y,45)&&!sprite(g,'scenery',4,x,y,45))return false;
   if(!reduced){ellipse(x,y-16,13+Math.sin(clock/140)*3,12,'#ffc25238')}
   return true;
 }
 if(o.house&&quality!=='low'&&!reduced){
   g.save();
   for(let i=0;i<4;i++){
     const a=(clock/3800+i*.25)%1;
     g.globalAlpha=.25*(1-a);ellipse(x+8+Math.sin(5*a)*5,y-56-a*33,3+6*a,4+4*a,'#fceddc');
   }
   g.restore();
 }
 if(o.house&&!classicArt&&stamp581(g,nature581,8+Math.abs(o.x+o.y)%3,x,y,83))return true;
 if(o.house||o.lava)return sprite(g,'scenery',o.house?(o.x<0?8:9):11,x,y,o.house?79:55);
 if(o.portal){
   gateLight(x,y);
   if((classicArt||!stamp581(g,nature581,13,x,y,73))&&!hdPlant(0,x,y,74)&&!loopArt('portal_loop',x,y,74)&&!sprite(g,'scenery',7,x,y,74))return false;
   if(!reduced)for(let i=0;i<8;i++){
     const a=clock*.002+i*.785;
     ellipse(x+15*Math.cos(a),y-27+18*Math.sin(a),1.3,1.3,'#c7ffff');
   }
   mark(o,x,y);return true;
 }
 let halfway=false,slot=0,id='actors',size=55,dir=1,dy=0,dx=0;
 const age=clock-attackAt,hit=clock-enemyHurtAt,life=clock-hurtAt;
 if(o.player||o.remote){
   id='hero';dir=o.player?v.dir:o.dir??1;
   size=o.player?58+evolution(s).stage*3+(s.bell?.forms||0)*3:53;
   if(o.player&&!reduced){
     if(age>=0&&age<320){
       const f=Math.floor(age/40);slot=12+(f>>1);halfway=!!(f%2);
       const u=age/320,thrust=u<.2?-4*Math.sin(u*5*Math.PI):18*Math.sin(Math.PI*Math.pow((u-.2)/.8,.65));
       dx=dir*thrust;dy=-Math.max(0,thrust)*.26;
     }else if(walk||running){
       const f=Math.floor((walk?Math.max(0,clock-walk.at):gaitTime)*16/STEP_MS)%16;
       slot=4+(f>>1);halfway=!!(f%2);
     }else{
       const f=[0,0,0,1,2,2,2,2,2,2,3,4,5,6,6,7,0,0,0,0][Math.floor(clock/88)%20];
       slot=f>>1;halfway=!!(f%2);
     }
     if(life>=0&&life<170)slot=2;
     else if(!walk&&!running&&age>320&&nearestWild()&&!packSafe(s)){
       slot=1;halfway=false;
       dir=nearestWild().x-nearestWild().y>=s.x-s.y?1:-1;
       dy=1.5+Math.sin(clock/132)*.8;
     }
     if(life>=0&&life<180)dx-=dir*5*Math.sin(Math.PI*life/180);
     if(clock-dodgeAt<320){dy=-18*Math.sin((clock-dodgeAt)/320*Math.PI)}
   }
 }else if(o.wolf){
   const b=realm.bosses.find(m=>m.key===o.enemy);
   if(b){id='monsters';slot=b.id;size=o.enemy==='raid'?76:70}
   else {
     slot=({wolf:8,boar:9,forest_wolf:10,valley_beast:11,ash_guardian:13})[o.enemy]??8;
     if(['wolf','boar','forest_wolf'].includes(o.enemy)&&wildernessTile110(o.x,o.y))size*=.88;
   }
   if(!reduced&&o.enemy===hitTarget&&hit>=0){
     if(hit<160)dx=7*Math.sin(hit/160*Math.PI);
     else if(!o.dying&&reaction&&hit<360){
       const f=Math.sin((hit-160)/200*Math.PI)*.48;
       dx=(reaction.x-x)*f;dy=(reaction.y-y)*f;
     }
   }
 }else if(o.npc){
   slot=o.actor?5+(o.actor-5)%3:o.name==='Кузнец Гром'?3:o.sage?1:s.region==='city'?2:s.region==='exile'?4:0;
 }else return false;
 if(!sheet(id))return false;
 if(o.remote&&!reduced&&o.gait?.phase<1){
   const f=Math.floor(o.gait.phase*16);
   slot=4+(f>>1);halfway=!!(f%2);
   dy=-Math.abs(Math.sin(o.gait.phase*Math.PI*2))*1.8*o.gait.strength;
 }else if(!reduced&&!o.player)dy+=Math.sin(clock*.0024+o.x)*.55;
 g.save();
 if(o.dying)g.globalAlpha=Math.max(0,1-(clock-deadEnemy.at)/400);
 if(o.player&&s.companion){
   const beside=cast.find(n=>n.zone===s.region&&closeTo(n.x,n.y));
   const pad=beside?(iso(beside.x,beside.y)[0]>=x?-40:40):-dir*37;
   const lift=movingPup();
   ellipse(x+pad,y-3,15,4,'#10202955');
   g.save();g.translate(x+pad,y-4-lift);g.scale(Math.sign(pad),1);
   resident53(g,23,39,true)||sprite(g,'actors',8,0,0,40);g.restore();
 }
 if(o.player){
   fireflyArt(x,y,dir);
   evolutionAura(x,y,evolution(s));
   if(wearsNight())nightSparkles(x,y,dir);
 }
 const keeper=o.npc&&!o.remote&&slot===0&&o.x===2&&o.y===1;
 const resting160=!walk&&!running&&age>=320&&life>=170&&clock-dodgeAt>=320&&clock-guardAt>=360;
 const focus=(keeper||o.player&&!usingForm())?hearthFocus160():0;
 if(focus){
   if(keeper){
     // Give the keeper room to turn toward the approaching player.
     const [px,py]=iso(visual.x,visual.y);
     const overlap=easeMotion160(1-Math.hypot(x-px,y-py)/47);
     // Pass behind the player when crossing from the far side.
     const arc=Math.min(1,Math.max(0,(px-x)/28));
     x+=overlap*36*Math.cos(Math.PI*arc);
     y-=overlap*(3+29*Math.sin(Math.PI*arc));
     dir=x>px?-1:1;
   }else if(resting160&&fireside160())dir=visual.x-visual.y<=1?1:-1;
   if(!reduced&&(keeper||resting160)){
     const beat=clock*.0028+(keeper?0:2.4);
     const elapsed=clock-spokenAt53-(keeper?0:390);
     const nod=fireside160()&&elapsed>0&&elapsed<460?Math.sin(elapsed*Math.PI/460):0;
     dx+=focus*(.54*Math.sin(beat)+dir*nod*1.6);
     dy-=focus*(.46*Math.cos(beat)-nod*1.15);
   }
   size*=1+.10*focus;
   g.save();g.globalAlpha*=focus;
   groundLight160(g,x+11,y+4,27,6,.31,'#15141de6','#16182077');
   groundLight160(g,x,y,26,12,0,'#ffbd6240','#ffd17a19');
   g.restore();
 }
 contact(g,x+dx*.7,y,size);
 g.translate(x+dx,y+dy);g.scale(dir,1);
 if(o.player)g.filter=coatFilter();
 if(o.player&&!reduced){
   const t=clock-dodgeAt;
   if(t>=0&&t<320&&(usingForm()||!characterPack.hasMotion('hero',dir,'dodge')))g.rotate(-.40*Math.sin(t*Math.PI/320));
   if(life>=0&&life<180)g.rotate(-.08*Math.sin(life/180*Math.PI));
   else if(!walk&&!running&&clock>=guardAt&&clock-guardAt<360&&(usingForm()||!characterPack.hasMotion('hero',dir,'guard')))g.scale(1.06,.87);
   if(walk||running)g.translate(0,-1.7*Math.abs(Math.sin((walk?clock-walk.at:gaitTime)*Math.PI*2/STEP_MS)));
 }

 if(o.wolf&&o.enemy===hitTarget&&!reduced&&reaction&&hit>160&&hit<380){
   g.save();g.scale(reaction.x>x?1:-1,1);clawFan(Math.sin(Math.PI*(hit-160)/220));g.restore();
 }
 if(id==='monsters'){
   const alert=hitTarget===o.enemy&&hit>=0&&hit<450;
   bossHalo(size,alert);bossSign53(slot,size,alert);
   if(!reduced){const breath=Math.sin(clock*.003+slot);g.rotate(alert?-.13*Math.sin(Math.PI*hit/450):.023*breath);g.scale(1-.018*breath,1+.04*breath)}
 }
 const pose57=o.player&&usingForm()?action57(slot):null;
 const role=id==='hero'?'hero':o.npc&&!o.remote&&o.name==='Торговец Марс'?'mars':
   o.npc&&!o.remote&&o.name==='Кузнец Гром'?'grom':o.npc&&!o.remote&&o.sage?'iva':o.npc&&(o.name==='Лиска'||!o.name&&!o.sage&&!o.actor&&s.region==='cradle')?'liska':null;
 const [pose,progress]=o.player&&!reduced
   ?characterPack.motion({attack:age,hurt:life,dodge:clock-dodgeAt,guard:clock-guardAt,
     walking:!!walk||running,gait:walk?clock-walk.at:gaitTime,clock})
   :o.remote&&!reduced&&o.gait?.phase<1?['walk',o.gait.phase*STEP_MS]:['idle',reduced?0:clock];
 const legacyForm=o.player&&usingForm()||o.remote&&o.form>=0;
 const rim=o.player&&zoomed&&wildernessView110(visual)>.25;
 if(rim){g.shadowColor='#120e18d9';g.shadowBlur=3;g.shadowOffsetY=1}
 const talking=!reduced&&!$('dialogue').hidden&&
   (role==='mars'&&$('dialogue').dataset.actor==='2'||role==='grom'&&$('dialogue').dataset.actor==='3'||role==='iva'&&$('dialogue').dataset.actor==='1');
 if(focus){
   if(!reduced&&(keeper||resting160)){
     const at=clock-spokenAt53-(keeper?0:390);
     const turn=fireside160()&&at>0&&at<720?Math.sin(at*Math.PI/720):0;
     g.rotate(focus*(.011*Math.sin(clock*.0024+(keeper?2:0))+.039*turn));
   }
   g.imageSmoothingQuality='high';
   if(quality!=='low'){
     const base=g.filter&&g.filter!=='none'?g.filter+' ':'';
     g.filter=base+'contrast('+(1+.23*focus)+') brightness('+(1+.19*focus)+') saturate('+(1+.16*focus)+')';
     g.shadowBlur=2;g.shadowColor='#ffbf73a8';g.shadowOffsetX=-1.5;g.shadowOffsetY=-.6;
   }
 }
 const alternate=role&&!legacyForm&&characterPack.draw(g,role,dir,talking?'talk':pose,progress,size);
 const painted=alternate||(o.wolf&&['wolf','forest_wolf'].includes(o.enemy)&&wolfStamp160({story:true},size,1,hitTarget===o.enemy&&hit>=0&&hit<220?.4:0,false,0))||(id==='hero'?(o.player&&formSprite(g,size,slot,undefined,pose57)||o.remote&&o.form>=0&&formSprite(g,size,slot,o.form)||hdCat(g,size,slot,halfway,o.player&&life>=0&&life<170)):
   o.npc&&!o.remote?villager53(o,x,y,slot,size):
   id==='monsters'&&hdBeast(slot,size,false,hitTarget===o.enemy&&hit>=0&&hit<450?Math.sin(hit*Math.PI/450):0));
 if(!painted){
 if(halfway&&life>=170&&sheet('mid_hero')){
   g.drawImage(sheet('mid_hero'),slot%4*144,Math.floor(slot/4)*144,144,144,-size*.5,-size*.89,size,size);
 }else if(!(o.wolf&&id==='actors'&&runBeast(slot,size*1.14,1,hitTarget===o.enemy&&hit>=0&&hit<360?Math.sin(hit*Math.PI/360):0,false)))sprite(g,id,slot,0,0,size);
 }
 if(rim||focus){g.shadowOffsetX=0;g.shadowBlur=0;g.shadowOffsetY=0;g.shadowColor='transparent'}
 g.filter='none';
 if(o.player){
   if(s.dodge||s.guard){g.strokeStyle=s.dodge?'#8aeaff':'#ffe19a';g.lineWidth=1.6;g.beginPath();g.arc(0,-22,27,0,7);g.stroke()}
   if(!alternate)regalia(size,slot,g,pose57);actionFX(size);
   if(wearsNight()){ellipse(10,-36,3.8,3.8,'#ffec99');ellipse(11.5,-37,3,3,'#263554')}
 }
 g.restore();mark(o,x,y);return true;
}
let dodgeAt=-1000;
const packagedSounds=new Set(['attack','click','heal','loot','memory_fragment','portal','rare_drop','step']);
const sampleAt=new Map(),sampleTicket=new Map();
function soundBuffer(id){
 if(audioBank.has(id))return audioBank.get(id);
 const pending=packagedSounds.has(id)?decodeSound('ember/'+id+'.wav'):hdAudio(id);
 if(!pending)return Promise.resolve(null);
 audioBank.set(id,pending);
 pending.then(buffer=>{if(!buffer&&audioBank.get(id)===pending)audioBank.delete(id)});
 return pending;
}
function sample(id,volume=.16){
 if(!audioReady()||+$('effects').value===0)return;
 const at=performance.now(),epoch=soundEpoch;
 const limit=id==='step'?230:id==='click'||id==='tap'?120:90;
 if(at-(sampleAt.get(id)??-Infinity)<limit)return;
 sampleAt.set(id,at);
 const ticket=(sampleTicket.get(id)||0)+1;
 sampleTicket.set(id,ticket);
 const p=visual?.dir*.32||0;
 soundBuffer(id).then(buffer=>{
  if(!audioReady()||epoch!==soundEpoch||sampleTicket.get(id)!==ticket)return;
  if(performance.now()-at>(id==='step'||id==='click'?160:420))return;
  if(!buffer){concert?.accent(id==='dash'?'dodge':id==='level'?'loot':id,p);return}
  const src=manageSound(audio.createBufferSource()),gain=audio.createGain();gain.gain.value=volume;
  src.playbackRate.value=id==='step'||id==='attack'?.94+Math.random()*.12:1;src.buffer=buffer;
  src.connect(gain);gain.connect(master);
  src.addEventListener('ended',()=>gain.disconnect(),{once:true});
  src.start();
 });
}
let poseAction='idle',poseTime=0;
function motionIcon(){
 if(document.documentElement.classList.contains('gilt')||!s||reduced||wearsNight()||paused||document.hidden||!$('avatar').firstChild)return;
 const name=$('avatar').dataset.key,now=performance.now();
 if(!name||!Object.hasOwn(atlas,name))return;
 const mode=now-poseTime<520?poseAction:'idle';
 const frame=mode==='idle'?Math.floor(now/150)%8:Math.floor((now-poseTime)/65)%8;
 const marker=name+mode+frame;
 if($('avatar').dataset.pose===marker)return;
 $('avatar').dataset.pose=marker;
 if(motionUrls.has(marker)){$('avatar').firstChild.src=motionUrls.get(marker);return}
 const [move,tail,paws]=motions[mode][frame];
 const svg=sprites[atlas[name]].replace(/translate\([^)]+\)/,move).replace(/M39 87 Q[^"]+/,tail).replace(/M48 91 l[^"]+/,paws);
 if(motionUrls.size>72)motionUrls.clear();
 const uri='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);
 motionUrls.set(marker,uri);$('avatar').firstChild.src=uri;
}
const motionUrls=new Map();
function feel(a,old,v){
 if(['attack','challenge','raid_attack'].includes(a.kind)){
   const harm=old.hp-v.hp;
   const blocked=!!(old.guard||old.dodge)&&a.kind!=='raid_attack';
   const [x,y]=iso(old.x,old.y);
   reaction=(harm>0||blocked)?{x,y,at:performance.now()+180,zone:old.region,
     protectedHit:blocked,text:(blocked?(old.dodge?'Уворот':'Блок'):'')+(harm>0?' −'+harm:'')}:null;
   if(blocked||harm>0)concert?.accent(blocked?(old.dodge?'dodge':'block'):'hit',-.28,.18);
 }
 const k=a.kind;
 if(k==='attack'||k==='challenge'||k==='raid_attack'){poseAction='attack';poseTime=performance.now();sample('attack')}
 if(k==='move'){poseAction='walk';poseTime=performance.now();if(Math.hypot(exactX(v)-exactX(old),exactY(v)-exactY(old))>.18)sample('step',.078)}
 if(k==='dodge'){dodgeAt=performance.now();sample('dash')}
 if(Math.floor(v.xp/30)>Math.floor(old.xp/30))sample('level');
 if(k==='choice'||k==='errand'||k==='learn')sample('click');
 if(v.region!==old.region)sample('portal');
 if(v.loot.length>old.loot.length)sample('loot');
 if(v.hp>old.hp)sample('heal');
}

// Project contact into world coordinates so the counterstrike follows the camera.
let reaction=null;
function counterEffect(){
 if(!reaction)return;
 const age=clock-reaction.at;
 if(age>780||s.region!==reaction.zone){reaction=null;return}
 if(age<0)return;
 const {x,y,text,protectedHit}=reaction;
 g.save();g.translate(x,y);g.globalAlpha=Math.min(1,(780-age)/280);
 g.strokeStyle=protectedHit?'#a5edff':'#ffac83';
 if(!reduced&&age<280){
   const radius=21+age/13;
   g.lineWidth=2;g.beginPath();g.arc(0,-23,radius,-2.5+age*.005,1.4+age*.005);g.stroke();
   for(let i=0;i<6;i++){
     const a=i*Math.PI/3+.1;
     g.beginPath();g.moveTo(radius*Math.cos(a),-20+radius*Math.sin(a));
     g.lineTo((radius+8)*Math.cos(a),-20+(radius+8)*Math.sin(a));g.stroke();
   }
 }
 g.font='bold 15px system-ui';g.lineWidth=3;g.textAlign='center';
 g.fillStyle=g.strokeStyle;g.strokeStyle='#261d2b';
 const top=-44-(reduced?0:age*.035);
 g.strokeText(text,0,top);g.fillText(text,0,top);g.restore();
}
function movingPup(){
 if(reduced)return 0;
 return walk?Math.abs(Math.sin((clock-walk.at)*Math.PI*2/STEP_MS))*4:Math.sin(clock*.004);
}

// Ground decorations are baked into the existing map surfaces, never into hit tests.
const groundSets={
 cradle:[0,1,0,0],forest:[1,0,1,3],valley:[0,3,1,0],city:[3,0,3,0],
 ash:[2],ice:[2],ruins:[3,2,3],under:[2],exile:[1,3],forbidden:[2,1,3],
 ancient:[3,0,1,3],ascended:[2,3]
};
function understory(ctx,x,y,n,width){
 if(quality==='low'||classicArt)return false;
 const img=sheet('understory'),set=groundSets[s.region];
 if(!img||!set)return false;
 const slot=set[n%set.length],w=width*(slot===1?1.32:1);
 const half=img.naturalWidth/2;
 ctx.save();ctx.translate(x,y);
 if(n&4)ctx.scale(-1,1);
 contact(ctx,0,0,w,.74);
 ctx.drawImage(img,(slot%2)*half,(slot>>1)*half,half,half,-w/2,-w*(slot<2?.78:.90),w,w);
 ctx.restore();return true;
}
const shadeStops=[[0,'#0b1321a6'],[.47,'#10151f60'],[1,'#0e192400']];
function contact(ctx,x,y,size,alpha=1){
 const w=size*.93,h=size*.22;
 ctx.save();ctx.globalAlpha*=alpha;
 ctx.drawImage(haloSheet('contact',shadeStops),x-w*.5,y-h*.5,w,h);ctx.restore();
}
const portalStops=[[0,'#95fffcbb'],[.5,'#30d8ff69'],[1,'#079fff00']];
function gateLight(x,y){
 if(quality==='low')return;
 g.save();
 const t=reduced?0:clock*.0015;
 g.globalAlpha=.78+.15*Math.sin(t*2);
 g.drawImage(haloSheet('gate',portalStops),x-52,y-16,104,32);
 g.translate(x,y-2);g.scale(1,.32);g.rotate(t*.42);
 g.strokeStyle='#b9ffff';g.lineWidth=.85;
 g.beginPath();
 for(let i=0;i<8;i++){
  const a=i*Math.PI/4;
  g.moveTo(32*Math.cos(a),32*Math.sin(a));g.arc(0,0,32,a,a+.54);
  g.moveTo(35*Math.cos(a),35*Math.sin(a));g.lineTo(39*Math.cos(a),39*Math.sin(a));
 }
 g.stroke();g.restore();
}
