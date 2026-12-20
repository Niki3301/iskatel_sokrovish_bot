// Positions and hits come from persisted server state. Tween only the drawing.
const stride=new Map();
const natureText={kit:'Путь ещё открыт',warden:'Хранитель · звери замечают на клетку позже',fang:'Клык · +3 урона по стае',balance:'Равновесие · лечение за пощаду'};
let impact=null,guardAt=-5000;
const distanceTo=(m,v=s)=>Math.abs(v.x-m.x)+Math.abs(v.y-m.y);
function nearestWild(){
 return s.pack.find(m=>m.hp&&m.mode==='warn'&&distanceTo(m)<=1)
  ||s.pack.find(m=>m.hp&&distanceTo(m)<=1);
}
function packSafe(v){
 if(v.first_night==='danger'&&v.region==='cradle'&&!v.x&&!v.y)return false;
 return Math.abs(v.x)+Math.abs(v.y)<=1||(Math.abs(v.x)===8&&v.y===0)
 ||realm.people.some(n=>n.zone===v.region&&distanceTo(n,v)<=1);
}
function wildAction(m,kind){
 if(!m||busy&&!pulseJob||!s.hp||packSafe(s))return;
 if(performance.now()<combatReady)return;
 combatReady=performance.now()+400;
 target=null;releaseKeys();
 act({kind:'wild_'+kind,foe:m.id,turn:m.turn});
}
function wildChange(a,old,v){
 const now=performance.now();
 if(a.kind==='wild_windup')return;
 if(a.kind==='wild_sweep'){sweepReady=now+6000;pulse53('sweep',6000)}
 if(a.kind.startsWith('wild_')&&a.kind!=='wild_sweep')pulse53(a.kind.slice(5),390);
 if(a.kind.startsWith('wild_'))combatReady=now+390;
 if(old.region!==v.region){stride.clear();impact=null}
 if(a.kind==='move'&&v.frontier&&v.frontier.lines.length>(old.frontier?.lines.length||0)){
   streakNotice(v.frontier.lines.at(-1));sample('memory_fragment');
 }
 const previous=new Map(old.pack.map(m=>[m.id,m]));
 for(const m of v.pack){
   const p=previous.get(m.id);
   if(p&&m.mode==='warn'&&p.mode!=='warn'&&m.breed!=null&&distanceTo(m,v)<=1)
     concert?.call(m.opener?7:m.breed,Math.sign(m.x-m.y-v.x+v.y)*.45);
 }
 updateWildMotion160(old,v,now,previous);
 if(a.kind.endsWith('guard'))guardAt=now;
 if(a.kind==='attack'&&old.guard)guardAt=now+120;
 const hit=v.wild_hit;
 if(hit&&old.wild_hit?.id!==hit.id){
   const m=v.pack.find(p=>p.id===hit.foe)||old.pack.find(p=>p.id===hit.foe);
   if(!m)return;
   if(hit.burst){burstFX={...hit.burst,at:now,zone:v.region};sample('rare_drop',.09)}
   if(hit.critical)concert?.accent('critical');
   impact={...hit,at:now,coins53:v.coins-old.coins};const k=hit.kind;
   packMotionUntil=Math.max(packMotionUntil,now+730);
   if(hit.apparition){
     apparitionAt=now;packMotionUntil=now+1350;
     sample('memory_fragment');if(!m.opener)streakNotice('Оглушение +'+hit.apparition+' с');
   }
   const [x,y]=iso(exactX(v),exactY(v));
   if(k==='rescue'){
     reaction={x,y,at:now,zone:v.region,protectedHit:true,text:'Пушок спас тебя!'};
     petJoy=now+1450;sample('heal');return;
   }
   if(k==='baited'){streakNotice('Зверь обманул. Дождись выпада!');return}
   if(hit.read==='interrupt')streakNotice('Крик сбит · стая не подошла');
   if(hit.instinct_move)streakNotice({ward:'Стойка · вернулась энергия',echo:'Эхо · окно ответа дольше',pounce:'Рывок · серия ускорена'}[hit.instinct_move]);
   else if(hit.perfect)streakNotice(k==='dodge'?'Идеальный уворот · ответь ударом':'Парирование · ответь ударом');
   if(k==='dodge'){dodgeAt=now;sample('dash')}
   if(k==='hit'&&m.breed!=null)concert?.call(m.opener?7:m.breed,Math.sign(m.x-m.y-v.x+v.y)*.47,true);
   else if(k==='hit'&&[8,9,11].includes(m.slot))sample(m.slot===9?'ram':'snarl',.09);
   if(k==='block')guardAt=now;
   if(k==='hit')hurtAt=now;
   if(['block','dodge','hit'].includes(k)){
     if(!hit.apparition)reaction={x,y,at:now,zone:v.region,protectedHit:k!=='hit',text:k==='dodge'?'Уворот':k==='block'?'Контрудар':'−'+hit.damage};
     concert?.accent(k,m.x-m.y>=v.x-v.y?.45:-.45);
   }else if(k!=='spare'){
     attackAt=now;hitTarget=m.id;sample('attack');
     if(visual)visual.dir=(m.x-m.y>=v.x-v.y)?1:-1;
   }
   if(!m.hp&&!m.shade)streakNotice(m.opener?"Бирка тени · +2 к урону по зверям":v.events.at(-1));
 }
 if(v.alpha_seen&&!old.alpha_seen)streakNotice('Вожак взял твой след!');
 if(v.nature!==old.nature)streakNotice(natureText[v.nature]);
 if(['sunrise','contract'].includes(a.kind)){
   sample('loot');[392,523,784].forEach((n,i)=>tone(n,n*1.05,.19,.09,'sine',i*.08));
 }
}
function updateWildMotion160(old,v,now,previous=new Map(old.pack.map(m=>[m.id,m]))){
 if(old.region!==v.region){stride.clear();return}
 const alive=new Set();
 for(const m of v.pack){
   if(m.hp)alive.add(m.id);
   const p=previous.get(m.id);
   if(!p?.hp||!m.hp||m.mode==='phase'){stride.delete(m.id);continue}
   if(p.x===m.x&&p.y===m.y)continue;
   const prev=stride.get(m.id);
   const duration=m.mode==='rush'||v.wild_hit?.push&&v.wild_hit.foe===m.id&&v.wild_hit.id!==old.wild_hit?.id?250:
     m.mode==='flee'?510:v.hunts?.run?660:m.mode==='chase'?730:Math.min(1450,Math.max(750,prev?(now-prev.at)*.85:1130));
   const facing=(m.x-p.x)-(m.y-p.y);
   const dir=facing===0?prev?.dir??1:facing>0?-1:1;
   const track=retargetMotion160(prev,p,m,now,duration,dir,2.1);
   if(track){track.seed=prev?.seed??motionSeed160(m.id)*5.5;stride.set(m.id,track);packMotionUntil=Math.max(packMotionUntil,now+duration)}
   else stride.delete(m.id);
 }
 for(const id of stride.keys())if(!alive.has(id))stride.delete(id);
}
function beastPosition(m,p,now){
 const snap=p&&!reduced?readMotion160(p,now):null;
 if(!snap?.moving)return {x:m.x,y:m.y,phase:1,strength:0};
 const breed=m.breed??m.slot??0,strideSize=[.99,.91,.72,1.12,.96,.78,1.04,.91,.85,.66,.82,.76][breed%12];
 return {x:snap.x,y:snap.y,...gaitMotion160(snap,p.seed??breed,strideSize)};
}
function packObjects(objects){
 for(const m of s.pack){
   if(m.mode!=='mist'&&concealed58(m))continue;
   if(m.trait==='ambush'&&!m.revealed&&!m.shade&&distanceTo(m)>2)continue;
   if(!m.hp&&!(impact?.foe===m.id&&clock-impact.at<390))continue;
   const p=stride.get(m.id),pos=beastPosition(m,p,clock);
   objects.push({...pos,wolf:true,wild:m,enemy:m.id,dir:p?.dir,name:m.name});
 }
}
function rememberRemote160(old,p,now){
 if(old&&old.region===p.region&&old.x===p.x&&old.y===p.y)return {...old,...p};
 const connected=old&&old.region===p.region;
 const d=connected?Math.hypot(p.x-old.x,p.y-old.y):0;
 const cadence=connected?now-old.lastMotionAt:650;
 const duration=Math.min(1700,Math.max(420,420+d*220,Math.min(1250,cadence*.38)));
 const dx=connected?(p.x-old.x)-(p.y-old.y):0;
 const dir=dx===0?old?.dir??1:dx>0?1:-1;
 const motion=connected?retargetMotion160(old.motion,old,p,now,duration,dir,4.7):null;
 if(motion)packMotionUntil=Math.max(packMotionUntil,now+duration);
 return {...p,motion,dir,lastMotionAt:now,seed:old?.seed??motionSeed160(p.id)*5.5};
}
function remoteObject160(p,now){
 const snap=p.motion&&!reduced?readMotion160(p.motion,now):null;
 const pos=snap?.moving?snap:p;
 return {x:pos.x,y:pos.y,npc:true,name:p.name+' · ур. '+p.level,remote:true,
         form:p.form,speaker:p.id,dir:p.dir,gait:gaitMotion160(snap,p.seed,.89)};
}
const jawPoints={8:[.18,.34],9:[.27,.47],10:[.18,.31],11:[.17,.4],13:[.17,.37],14:[.18,.33]};
function drawWild(o,x,y){
 const m=o.wild,[px,py]=iso(visual.x,visual.y),t=o.phase;
 const age=impact?.foe===m.id?clock-impact.at:9999;
 const wave=age<0||age>=380||reduced?0:Math.sin(age*Math.PI/380);
 const charging=m.mode==='warn'&&distanceTo(m)<=1&&!packSafe(s),rush=['hit','block','dodge'].includes(impact?.kind);
 const leap=wave*(rush?.67:-.15),recoil=wave*(impact?.kind==='evade'?17:0);
 if(m.mode==='mist'&&distanceTo(m)>1){ellipse(x,y-12,22,10,'#b9dfff55');return true}
 if(m.opener){
   const approach=reduced?0:Math.max(0,1-(clock-(openingAt??clock))/760);
   x+=30+approach*68;y-=24+approach*32;
 }else x+=separationMotion160(x-px,y-py,53,24);
 const roaming=['roam','flee','stalk'].includes(m.mode);
 const dir=roaming&&o.dir?o.dir:px<x?1:-1;
 const gait=t<1?Math.sin(t*Math.PI*4)*o.strength:0;
 const size=wildernessWildSize110(m);
 g.save();
 if(!m.hp)g.globalAlpha=Math.max(0,1-age/390);
 else g.globalAlpha=wildernessFaunaAlpha110(m);
 if(s.watch?.raid?.ids.includes(m.id)){ellipse(x,y,21,8,"#ff572a66");drawFlare(x,y-48)}
 if(charging){
   warning58(m,x,y,px,py);
 }
 if(m.shade||m.opener){
   g.save();g.strokeStyle=m.opener?'#ff8b38':m.rage?'#ff602e':m.elite?'#ffbf57':'#9f82ff';
   g.lineWidth=m.elite?2.5:1.4;g.beginPath();g.ellipse(x,y,21,8,0,0,7);g.stroke();
   if(!reduced&&quality!=='low')for(let i=0;i<5;i++){
     const a=(i/5+clock/1250)%1;
     g.globalAlpha=1-a;g.fillStyle=g.strokeStyle;g.fillRect(x+Math.sin(i*9+a)*20,y-a*40,2,4);
   }
   g.restore();
 }
 contact(g,x+(px-x)*leap+recoil*dir,y+(py-y)*leap,size,1-wave*.45);
 g.translate(x+(px-x)*leap+recoil*dir,y+(py-y)*leap-recoil-Math.abs(gait)*2.2-wave*6);
 g.scale(dir,1);g.rotate(.045*gait+wave*.13);
 if(!reduced&&!m.hp&&impact?.kind!=='spare'){
   const f=Math.min(1,Math.max(0,age/390));
   g.translate(8*f,0);g.rotate(.54*f);g.scale(1,.99-.48*f);
 }
 if(!reduced&&m.mode==='stun')g.rotate(Math.sin(clock/83)*.11);
 if(charging){
   g.scale(1.08,.89);
   if(!reduced){
     const windup=Math.sin(clock/160);
     if(m.pattern==='ram')g.translate(3+windup*2,0);
     if(m.pattern==='howl')g.rotate(.15+windup*.045);
     if(m.pattern==='rip')g.translate(-3,-Math.abs(windup)*2);
   }
 }
 if(!reduced)g.scale(1,1+Math.sin(clock/310+m.slot)*.021);
 if(rush&&wave&&!reduced){g.save();g.scale(-1,1);clawFan(wave);g.restore()}
 if(m.elite)bossHalo(size,charging);
 if(m.shade&&m.elite&&sheet('monsters')){
   hdBeast(realm.zones.indexOf(s.region),size*1.1,t<1,wave,charging,t)||sprite(g,'monsters',realm.zones.indexOf(s.region),0,0,size*1.1);
 }else if(!(typeof wolfStamp160==='function'&&wolfStamp160(m,size,t,wave,rush,o.strength))&&!animal58(m,size,t,wave,rush,o.strength)&&!(m.art!==undefined&&hdBeast(m.art,size,t<1,wave,charging,t))&&!runBeast(m.slot,size,m.opener&&!reduced&&clock-openingAt<760?Math.max(0,(clock-openingAt)/760):t,wave,charging))sprite(g,'actors',m.slot,0,0,size);
 if((charging||m.elite||m.mode==='chase')&&m.hp&&!(m.shade&&m.elite)&&![8,9,10,11,13,14].includes(m.slot)){
   // Eye positions within the non-uniform creature atlas.
   const [u,v]=jawPoints[m.slot]||jawPoints[8];
   const lit=charging||m.elite;
   const glow=lit&&!reduced?1+.24*Math.cos(clock*.018):1;
   ellipse((u-.5)*size,(v-.89)*size,2*glow,1.3,lit?'#ff643a':'#ffa836');
   ellipse((u-.5)*size,(v-.89)*size,1,.6,'#fff3af');
 }
 if(wave&&impact.kind==='parry')ward(0,-18,22,wave);
 g.restore();
 if(impact?.foe===m.id&&impact.kind!=='hit'&&impact.kind!=='dodge')burst53(x,y,age,impact.critical,!m.hp,impact.kind==='spare');
 if(m.hp){
   if(m.hp<m.max||charging||m.shade){
     const lift=Math.min(47,Math.round(size*.76));
     g.fillStyle='#251a27';g.beginPath();g.roundRect(x-19,y-lift,38,5,2.5);g.fill();
     g.fillStyle=charging?'#ffcd66':'#f26d66';g.fillRect(x-17,y-lift+2,34*m.hp/m.max,2);
   }
   if(distanceTo(m)<5)mark(o,x,y);
 }
 const secondary=impact?.kind==='sweep'&&clock-impact.at<500&&impact.splash?.find(pair=>pair[0]===m.id);
 if(secondary){
   g.save();g.fillStyle='#abffea';g.font='bold 14px system-ui';g.fillText('−'+secondary[1],x-8,y-42-(clock-impact.at)/30);g.restore();
 }
 if(age>=0&&age<680&&impact.kind!=='hit'){
   const words={rescue:'Оглушён',parry:'Блок',evade:'Уворот',spare:'Свобода',dodge:'Промах'};
   g.save();g.font='bold 13px system-ui';g.textAlign='center';g.lineWidth=3;g.strokeStyle='#191723';g.fillStyle='#ffe9a6';
   const label=words[impact.kind]||(impact.kind==='finish'?'Добивание ':impact.charged?'Пробой ':impact.counter?'Ответ ':impact.critical?'Крит! ':impact.combo>=3?'×'+impact.combo+' ':'')+'−'+impact.damage;
   if(impact.critical){g.fillStyle='#ffcb48';g.font='900 18px system-ui'}
   g.strokeText(label,x,y-32-age/21);g.fillText(label,x,y-32-age/21);g.restore();
 }
 return true;
}
function ward(x,y,r,f){
 g.save();g.globalAlpha=f;g.translate(x,y);g.fillStyle='#48dffe50';g.strokeStyle='#adfaff';g.lineWidth=2;
 for(let i=0;i<2;i++){g.beginPath();for(let j=0;j<6;j++)g.lineTo(r*Math.sin(j*Math.PI/3),r*Math.cos(j*Math.PI/3));g.closePath();g.stroke();g.fill();r-=4}
 g.restore();
}
function clawFan(f){
 g.save();g.translate(3,-19);g.rotate(-.8+f);
 g.globalAlpha=f;g.strokeStyle='#ff996d';g.lineWidth=2;
 for(let j=0;j<3;j++){g.beginPath();g.arc(5,0,20+4*j,-1.45,1.35);g.stroke()}
 g.restore();
}
function actionFX(size){
 if(reduced)return;
 combatFX58();
 const age=clock-attackAt,block=clock-guardAt,roll=clock-dodgeAt;
 if(block>=0&&block<600)ward(5,-22,27+block/65,Math.sin(block*Math.PI/600));
 if(roll>=0&&roll<360){
   g.save();g.strokeStyle='#9afcff';g.globalAlpha=1-roll/360;
   for(let i=0;i<5;i++){g.beginPath();g.moveTo(-26,-2-i*4);g.quadraticCurveTo(0,14-i*4,27,-13-i*4);g.stroke()}g.restore();
 }
 if(impact?.kind==='sweep'&&clock-impact.at<460){
   const p=Math.max(0,(clock-impact.at)/460);
   g.save();g.globalAlpha=1-p;g.strokeStyle='#95fff4';g.lineWidth=4*(1-p)+1;
   g.beginPath();g.ellipse(0,-10,17+p*52,8+p*25,-.2,6*p,6*p+5.5);g.stroke();g.restore();
 }
 if(age<0||age>380)return;
 const t=age/380;
 if(t>.18&&t<.9){
   g.save();g.globalAlpha*=Math.sin((t-.18)*Math.PI/.72);
   hdFrame(g,'ui',2,2,size*.59,-2,size*1.08);g.restore();
 }
 if(quality!=='low'&&t>.24){
   const f=(t-.24)/.76;
   g.save();g.translate(size*.42,-size*.39);g.globalAlpha=(1-f)**2;g.lineCap='round';
   for(let i=0;i<9;i++){
     const a=i*2.4,r=(10+i%4*6)*Math.sqrt(f);
     g.strokeStyle=i%2?'#fff7b5':'#ff9643';g.lineWidth=1.6;
     g.beginPath();g.moveTo(Math.cos(a)*r,Math.sin(a)*r+8*f*f);
     g.lineTo(Math.cos(a)*(r+6),Math.sin(a)*(r+6)+8*f*f);g.stroke();
   }
   g.restore();
 }
 g.save();g.translate(4,-size*.36);g.rotate(-1.2+t*2.2);
 g.globalAlpha=Math.sin(Math.PI*t);
 for(let i=0;i<3;i++){
   g.fillStyle=['#fff6c4','#ffe28c','#ff9859'][i];
   const r=42-i*5;g.beginPath();g.moveTo(1,-r);
   g.bezierCurveTo(r*1.6,-r*.6,r*.87,r*.42,8,r*.85);
   g.quadraticCurveTo(r*1.53,-4,1,-r);g.fill();
 }
 g.restore();
}
function regalia(size,slot,g,pose){
 const stage=evolution(s).stage;
 const colors=activePalette()||({warden:['#198b80','#b4ffe8'],fang:['#a22b39','#ffcf71'],balance:['#5940ae','#b2edff']})[s.nature]||['#246094','#ffe096'];
 const [base,trim]=colors;
 g.save();g.scale(size/60,size/60);
 const evolved=pose&&usingForm();
 if(slot>=12&&!evolved)g.translate(2,3);
 if(evolved){
  const [mode,t]=pose;
  const offset={fallen:9,guard:7,run:-3,dodge:-4,hurt:-1}[mode]??0;
  g.translate(0,offset);
 }
 const patch=(path,fill,stroke=trim,w=1.2)=>{let p=new Path2D(path);g.fillStyle=fill;g.strokeStyle=stroke;g.lineWidth=w;g.fill(p);g.stroke(p)};
 if(activePalette()&&!reduced&&quality!=='low'){
   for(let i=0;i<8;i++){
     const age=(clock/1150+i/8)%1;
     g.save();g.globalAlpha=Math.sin(Math.PI*age);
     g.translate(-9-age*(walk?49:24),-16-age*24+Math.sin(i*5)*9);g.rotate(age*3);
     patch('M0 -3L1 -1L3 0L1 1L0 3L-1 1L-3 0L-1 -1Z',trim,base,.5);g.restore();
   }
 }
 const ramp=(x,y,u,v,...colors)=>{
   const grad=g.createLinearGradient(x,y,u,v);
   colors.forEach((color,i)=>grad.addColorStop(i/(colors.length-1),color));return grad;
 };
 g.lineJoin='round';g.lineCap='round';
 const seam='#402123',shade='#151831';
 const silk=ramp(-14,-27,-15,-12,trim,base,shade,base,shade);
 const gold=ramp(3,-46,3,-37,'#fff9df',trim,'#b47932',trim,'#653726');
 const jewel=(x,y,r)=>{
   g.save();g.translate(x,y);g.scale(r,r);
   patch('M0 -1.3L1 -.1L0 1.25L-1 -.1Z',ramp(-.6,-1,.4,1,'#f1ffff','#29e3e2','#116a9f','#231d5b'),trim,.34);
   patch('M0 -1L.1 .15L-.7 -.15Z','#fff9d7','#fff9d7',.08);g.restore();
 };
 if(!usingForm()&&(stage||activePalette()||s.nature!=='kit')){
   const sway=reduced?0:Math.sin(clock/(walk?80:240))*2.8;
   const cape='M6 -23 C-8 -30 -15 '+(-19+sway)+' -31 '+(-24+sway)+' L-25 -19 L-29 '+(-14+sway)+' Q-16 -11 2 -17Z';
   patch(cape,silk,seam,1.6);patch(cape,silk,trim,.62);
   patch('M-5 -22 Q-19 '+(-15+sway)+' -25 '+(-19+sway)+' Q-19 -21 -5 -22Z',base,trim,.36);
   patch('M-3 -25 Q6 -20 17 -23 L14 -18 Q6 -15 -3 -22Z',silk,seam,.76);
 }
 if(s.armor||s.equipped_loot.armor){
   for(let j=2;j>=0;j--){
    g.save();g.translate(-j*5,-j*1.1);g.rotate(-j*.12);
    const plate='M-8 -22 Q-5 -25 1 -23 Q5 -20 4 -16 Q2 -12 -4 -10 Q-9 -14 -8 -22Z';
    const metal=ramp(-6,-24,-3,-11,'#fbffff',j?base:'#7795aa',shade,base,shade);
    patch(plate,metal,seam,1.8);patch(plate,metal,trim,.7);
    patch('M-7 -18Q-2 -16 3 -19Q0 -16 -6 -16Z',trim,'#fff7ca',.22);
    ellipseOn(g,-5,-21,.75,.75,'#fff5ce');
    if(!j)jewel(-2,-16,1.85);
    g.restore();
   }
 }
 if(!usingForm()&&(stage>=2||activePalette())){
   const crown='M2 -42L8 -40L9 -44L12 -41L16 -47L19 -41L23 -44L22 -38Q13 -36 4 -38Z';
   patch(crown,gold,seam,1.55);patch(crown,gold,trim,.5);
   patch('M5 -40Q13 -38 22 -40L21 -38Q12 -36 5 -38Z',base,trim,.45);
   jewel(15,-41,2.2);ellipseOn(g,15.6,-46,.8,.8,'#fffce5');
 }
 if(s.amulet||s.accessory||s.equipped_loot.accessory){
   patch('M2 -21Q10 -17 19 -22Q14 -17 10 -17Z',trim,seam,.6);
   ellipseOn(g,11,-17,4.4,4.9,seam);jewel(11,-17,3.15);
 }
 if(s.weapon||s.equipped_loot.weapon){
   if(evolved)paw57(g,s.archive.growth.active,...pose);
   patch('M6 -11 Q10 -10 14 -13 L17 -7 L9 -5Z',silk,trim,.82);
   const ivory=ramp(10,-8,12,-1,'#558092','#ecffff','#9ad9fa','#335885');
   for(let i=2;i>=0;i--){g.save();g.translate(i*2.3,-i*1.25);patch('M10 -6 L12 -8 Q18 -7 20 -1 Q15 -4 11 -3Z',ivory,shade,.62);g.restore()}
 }
 g.restore();
}
function enrich(ctx){
 // Low details along the clearing, kept off the central path.
 for(const [x,y,n,w] of [[341,240,1,44],[495,360,4,36],[586,266,5,39],[382,316,2,25]])understory(ctx,x,y,n,w);
 const index=zones.indexOf(s.region);
 ctx.save();
 for(let i=0;i<46;i++){
   const u=(i*37+17)%151/10-7.5,v=(i*61+3)%149/10-7.4;
   if(Math.abs(u-v)<1.1||Math.abs(u+v)<1.2||Math.abs(v)<.9)continue;
   const [x,y]=iso(u,v),slot=(index===4||index===7||index===9)?[6,11,14][i%3]:index===5||index===11?[6,14,14][i%3]:[12,13,14,13][i%4];
   if(i%3!==1&&understory(ctx,x,y,i,21+i%12))continue;
   ellipseOn(ctx,x,y,10,3,'#10252142');sprite(ctx,'scenery',slot,x,y,12+i%13);
 }
 for(const [x,y,id] of [[-6,1,6],[0,8,5],[-5,-5,10]]){
   const [a,b]=iso(x,y);sprite(ctx,'scenery',id,a,b,id===9?73:47);
 }
 ctx.restore();
}
function ellipseOn(ctx,x,y,w,h,color){ctx.fillStyle=color;ctx.beginPath();ctx.ellipse(x,y,w,h,0,0,7);ctx.fill()}
function wind(){
 if(reduced||quality==='low')return;
 g.save();
 const [a,b]=iso(visual.x,visual.y);
 const ash=['ash','under','forbidden'].includes(s.region);
 for(let i=0;i<21;i++){
   const t=(clock/5500+i*.381)%1,x=a+(i*71%369)-184+t*28,y=b+(i*99%251)-130-45*t;
   g.globalAlpha=.72*Math.sin(t*Math.PI);
   ellipse(x,y,1.3,.9,ash?'#ffa55c':'#fff196');
 }
 g.restore();
}
const combatGlyphs={
 strike:'M5 26Q8 10 23 3Q13 13 5 26ZM12 29Q15 13 29 6Q20 17 12 29ZM20 29Q23 19 30 16Q25 23 20 29Z',
 block:'M16 3L28 8Q28 23 16 29Q4 23 4 8ZM16 7L9 10Q9 20 16 24Z',
 dodge:'M3 9L11 16L3 24H9L17 16L9 9ZM14 6L23 16L14 26H21L30 16L21 6Z',
 spare:'M16 28L5 16C-2 6 10 0 16 9C22 0 34 6 27 16Z',
 sweep:'M3 20Q16 6 27 16Q16 10 3 26ZM6 14Q15 0 27 10L30 5L31 16Q19 5 6 14ZM10 26Q17 16 28 20Q20 20 10 26Z'
};
let sweepReady=0,combatReady=0;
function setupCombat(){
 const assist=$('assistWild');
 try{assist.checked=localStorage.getItem('purr.assist')==='1'}catch{}
 assist.onchange=()=>{try{localStorage.setItem('purr.assist',assist.checked?'1':'0')}catch{}};
 for(const [k,title] of Object.entries({strike:'Удар',block:'Блок',dodge:'Уворот',spare:'Щадить',sweep:'Вихрь'})){
   const btn=regionButton($('combatPad'),'',()=>wildAction(nearestWild(),k),k);
   btn.id='combat_'+k;
   btn.innerHTML='<svg aria-hidden="true" viewBox="0 0 32 32"><path fill-rule="evenodd" d="'+combatGlyphs[k]+'"/></svg><span>'+title+'</span>';
   btn.title=({strike:'Удар · пробел',block:'Контрудар · F · 5 энергии',dodge:'Уворот · Q · 9 энергии',spare:'Отпустить зверя',sweep:'Удар по стае · 18 энергии · 6 секунд'})[k];
 }
 bind58();
}
function packPanel(){
 huntPanel();$('huntJournal').hidden=practice||!s.honors;
 const d=s.daily;
 $('atelier').classList.toggle('ready',!practice&&(!d.sunrise||[['roads',12],['guard',1],['resolve',2]].some(([k,n])=>d[k]>=n&&!d.taken.includes(k))));
 const panel=$('danger'),m=nearestWild(),pad=$('combatPad');
 pad.hidden=!(s.hp&&m&&!packSafe(s)&&!s.echo&&!s.moon&&s.embers.lane===null);
 localRaid();
 panel.hidden=pad.hidden||!!m?.opener;
 if(pad.hidden){panel.dataset.key='';return}
 const warn=m.mode==='warn';
 $('combat_spare').hidden=!!m.shade||m.hp*2>m.max;
 $('combat_spare').disabled=performance.now()<combatReady;
 $('combat_sweep').hidden=practice;
 $('combat_block').disabled=!warn||s.energy<5;
 $('combat_dodge').disabled=!warn||s.energy<9;
 $('combat_sweep').disabled=s.energy<18||performance.now()<sweepReady;
 pad.classList.toggle('incoming',warn);combatClock58();
 const f=s.instinct;
 const eligible=f?.enabled&&!m.opener&&!m.shade;
 const key=[m.id,m.mode,m.hp,m.turn,m.strike,eligible&&f.charge,eligible&&f.left].join('/');
 if(panel.dataset.key===key&&!m.opener)return;
 panel.dataset.key=key;
 const pattern={...patterns58,howl:'Вой · зовёт стаю',ram:'Таран · блок!',rip:'Рывок · уворот!',despair:'Последний бросок',bite:'Готовит удар'};
 const hint=m.rage&&warn?'Ярость · блокируй таран!':warn&&m.tell?tell65(m):warn?pattern[m.pattern]||'Готовит удар':m.mode==='stun'?'Оглушён · бей!':'Держи дистанцию';
 if(m.opener){
   const title=$('route').querySelector('strong');
   if(title){
    title.textContent=m.hp*2<=m.max?'Она узнала тебя…':m.turn===0&&s.hp===100?'Я был тобой.':m.mode==='stun'?'Время замерло':'Тень у огня · '+m.hp;
    info(title,m.hp*2<=m.max?'Пощади или добей':warn?'Блок — позвать двойника':'Двойник держит тень. Бей!','small');
   }
 }else{
   if($('play').classList.contains('folded'))foldGoal(false);
   panel.replaceChildren();
   info(panel,m.name+' · '+m.hp+'/'+m.max,'strong');
   info(panel,(m.curse?m.curse+' · слабость '+elements[m.weak]+' · ':'')+hint,'small');
   if(eligible&&(f.charge||f.left)){
     if(f.left)info(panel,f.name+' · '+f.left+' хода','small');
     else if(f.charge===100)regionButton(panel,'Пробудить инстинкт',()=>wildAction(nearestWild(),'instinct'),'instinctReady');
     else info(panel,'Инстинкт · '+f.charge+'%','small');
     if(instinctHints65[f.name])info(panel,instinctHints65[f.name],'small');
   }
 }
 if(warn){$('play').scrollTop=0;concert?.accent('alert')}
}
setInterval(()=>{
 if(!s||$('combatPad').hidden||document.hidden||paused)return;
 const left=Math.max(0,Math.ceil((sweepReady-performance.now())/1000)),btn=$('combat_sweep');
 $('combat_spare').disabled=performance.now()<combatReady;
 if(!practice){
   btn.disabled=!!left||s.energy<18;
   btn.lastChild.textContent=left?left+' с':'Вихрь';
 }
 if(hold58||tracker54||practice||s.hunts?.run||!$('assistWild').checked||busy||walk||target||!started||$('play').hidden||document.querySelector('dialog[open]'))return;
 const m=nearestWild();
 if(m&&!m.opener&&!m.elite&&m.hp*2>m.max&&performance.now()>combatReady)wildAction(m,'assist');
},280);
function packClock(){
 if(!$('storyPad').hidden||s?.rain?.run||$('exp77')?.open)return;
 if(!started||!s||busy||walk||target||paused||document.hidden||!s.hp||s.echo||s.moon||s.embers.lane!==null||$('play').hidden||($('huntBook').open||$('quickChat').open||$('archive').open||$('boutique').open))return;
 pulseJob=act({kind:'prowl'}).finally(()=>{pulseJob=null});
}
setInterval(()=>{if(!s?.hunts?.run)packClock()},2100);

const cases=[
 ['purr_cinder','Янтарный закат','#a33a24','#ffcb63','Огненная мантия и золотой венец',0],
 ['purr_tide','Ледяной прилив','#12559d','#9dfffa','Синий плащ и ледяная корона',163],
 ['purr_thorn','Лесной дозор','#116543','#cfff78','Изумрудный плащ и венец чащи',71],
 ['purr_eclipse','Затмение','#582384','#ffadef','Аметистовая мантия и звёздный венец',253]
];
let selected='',ownedCases=new Set(),caseCatalog=[],caseBusy=false,tryCase='',caseTimer;
function activePalette(){
 if(preview&&!tryCase)return;
 const pick=cases.find(([id])=>id===(tryCase||(ownedCases.has(selected)?selected:'')));
 return pick&&pick.slice(2,4);
}
function caseLook(item,trial){
 clearTimeout(caseTimer);tryCase='';clearTimeout(previewTimer);preview=false;$('outfit').hidden=true;
 if(trial){
   tryCase=item[0];caseTimer=setTimeout(()=>{tryCase='';dirty=true},12000);
 }else{
   selected=selected===item[0]?'':item[0];
   try{storage?.setItem('purr.outfit',selected)}catch{}
 }
 $('boutique').close();tab('play');dirty=true;
}
function coffer(box,base,trim,open){
 const badge=info(box,'','span');badge.className='coffer'+(open?' unlocked':'');
 badge.style.setProperty('--shell',base);badge.style.setProperty('--edgeGold',trim);
 box.style.setProperty('--jewel',base);
 const index=cases.findIndex(item=>item[2]===base);
 badge.style.backgroundPosition=(index>=0?index*100/3:open?100/3:0)+'% '+(index<0?100/3:0)+'%';
 if(open&&index>=0)badge.classList.add('owned');
}
function drawVault(){
 if(!s)return;
 const root=$('vault');root.replaceChildren();
 if(specialShop(root))return;
 const d=s.daily;
 const free=info(root,'','div');free.className='goods';
 coffer(free,'#245066','#ffd27d',d.sunrise);
 const text=info(free,'','div');
 info(text,'Сундук рассвета','strong');
 info(text,practice?'Нужен онлайн-мир.':d.sunrise?'Открыт · новый в 03:00 МСК':'Бесплатно раз в день · 15–35 монет и 3–10 опыта','small');
 if(!practice&&!d.sunrise)regionButton(text,'Открыть бесплатно',()=>act({kind:'sunrise',day:d.day}),'goldBtn');
 if(!practice){
   const tasks=document.createElement('details');root.append(tasks);
   info(tasks,'Задания дня · '+d.taken.length+'/3','summary');
   for(const [k,name,n,pay] of [['roads','Пройти 12 клеток',12,14],['resolve','Победить или пощадить',2,20],['guard','Защититься от удара',1,12]]){
     const r=info(tasks,'','div');r.className='task';
     info(r,name+' · '+Math.min(d[k],n)+'/'+n,'span');
     if(d.taken.includes(k))info(r,'Получено','small');
     else regionButton(r,'+'+pay+' монет',()=>act({kind:'contract',task:k,day:d.day})).disabled=d[k]<n;
   }
   tasks.open=!!$('boutique').dataset.tasks;
   tasks.ontoggle=()=>{$('boutique').dataset.tasks=tasks.open?'1':''};
 }
 info(root,'Коллекция · облики навсегда','h3');
 info(root,'В каждом сундуке один указанный комплект. Боевые свойства не меняются.','small');
 for(const item of cases){
   const [id,title,base,trim,desc]=item,row=info(root,'','div');row.className='goods';
   coffer(row,base,trim,ownedCases.has(id));
   const body=info(row,'','div');info(body,title,'strong');info(body,desc,'small');
   const owned=ownedCases.has(id),product=caseCatalog.find(p=>p.id===id);
   info(body,owned?(selected===id?'Куплен · надет':'Куплен'):(product?'Цена: '+product.price:'Только примерка'),'small');
   regionButton(body,owned?(selected===id?'Снять':'Надеть'):'Примерить · 12 с',()=>caseLook(item,!owned));
   if(!owned&&product)regionButton(body,'Купить · '+product.price,()=>buyCase(item),'goldBtn');
 }
 const gold=caseCatalog.find(p=>p.id==='purr_gold_250');
 const purse=info(root,'','div');purse.className='goods';info(purse,'','span').className='bullion';info(purse,'250 монет','strong');
 if(gold&&s.gold_shop&&!practice)regionButton(purse,'Купить · '+gold.price,()=>goldPayment(true),'goldBtn');
 else info(purse,'Пополнение временно недоступно','small');
}
async function buyCase(item){
 if(caseBusy||shopBusy||ownedCases.has(item[0])||!shopApi)return;
 caseBusy=true;
 try{
   const purchase=await shopApi.purchase({id:item[0]});
   if(purchase?.productID!==item[0])throw Error();
   ownedCases.add(item[0]);caseLook(item,false);sample('loot');
   streakNotice(item[1]+' · комплект надет');
 }catch{$('vaultStatus').textContent='Покупка не завершена. Можно проверить покупки ещё раз.'}
 finally{caseBusy=false;drawVault()}
}
async function goldPayment(buy){
 if(!isYa||practice||!s.gold_shop||caseBusy||shopBusy||busy)return;
 caseBusy=true;busy=true;
 try{
   const api=await ysdk.getPayments({signed:true});
   const receipt=buy?await api.purchase({id:'purr_gold_250',developerPayload:s.public_id}):await api.getPurchases();
   if(!receipt.signature)throw Error();
   const r=await request('/receipt',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({signature:receipt.signature})});
   if(!r.ok)throw Error();
   const v=await r.json(),tokens=v.consumed;delete v.consumed;
   s=remember(v);render();
   if(buy&&!tokens.length)throw Error();
   for(const token of tokens)await api.consumePurchase(token);
   if(tokens.length)$('vaultStatus').textContent='Монеты зачислены';
 }catch{$('vaultStatus').textContent='Не удалось подтвердить пополнение. Проверь покупки.'}
 finally{caseBusy=false;busy=false;drawVault()}
}
function dailyNotice(a,v){
 if(!['sunrise','contract'].includes(a.kind))return;
 $('vaultStatus').textContent=v.events.at(-1);
 $('vaultStatus').scrollIntoView({block:'nearest'});
}

// Keep the original action handlers and their target checks for story encounters.
function storyControls(){
 const pad=$('storyPad');
 pad.replaceChildren();pad.hidden=true;
 if(!s.hp||s.echo||s.moon||s.embers.lane!==null||s.hunts?.run||s.first_night==='danger')return;
 const actions=[...document.querySelectorAll('#actions button,#cityServices button,#interact button')];
 const attack=actions.find(b=>/^Атаковать/.test(b.textContent)&&!b.textContent.includes('общего'));
 if(!attack)return;
 // Keep the story target selected through the block / counterattack sequence.
 $('combatPad').hidden=true;
 $('danger').hidden=true;
 const controls=[
  ['strike',attack,'Удар'],
  ['block',actions.find(b=>/^(Защит|Сильный удар! Защит)/.test(b.textContent)),'Блок'],
  ['dodge',actions.find(b=>b.textContent.startsWith('Уклонение ·')),'Уворот']
 ];
 for(const [k,action,label] of controls){
   if(!action)continue;
   action.hidden=true;
   const b=regionButton(pad,'',()=>{releaseKeys();action.click()},k);
   b.title=action.textContent;
   b.setAttribute('aria-label',action.textContent);
   b.innerHTML=$('combat_'+k).innerHTML;
   b.lastChild.textContent=label;
   if(k==='strike')info(b,action.textContent.match(/\d+ HP/)?.[0]||'','small');
   b.disabled=action.disabled||k==='dodge'&&s.energy<(s.skills.includes('shadow')?12:18);
 }
 pad.hidden=false;
}
