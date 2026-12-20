const rainTiles76=new Map(rainMap76.tiles.map(([x,y,k])=>[x+','+y,k]));
const rainChunks76=new Map();
for(const [x,y,tile] of rainMap76.tiles){
 const k=Math.floor(x/5)+','+Math.floor(y/5);
 if(!rainChunks76.has(k))rainChunks76.set(k,[]);
 rainChunks76.get(k).push([x,y,tile]);
}
const rainChunkX76=rainMap76.tiles.map(([x])=>Math.floor(x/5)),rainChunkY76=rainMap76.tiles.map(([,y])=>Math.floor(y/5));
const rainBounds76=[Math.min(...rainChunkX76),Math.max(...rainChunkX76),Math.min(...rainChunkY76),Math.max(...rainChunkY76)];
let rainStamp76='',rainBusy76=false,rainNote76='',rainFocus76='',rainJournalOpen78=false;
function rainEnabled76(){return !practice&&s?.region==='cradle'&&!!s.rain}
function damLow82(){return s.rain.dam82?.water==='low'}
function rainSolid76(zone,x,y){
 if(zone!=='cradle'||!rainEnabled76())return null;
 if(wardOpen120(x,y))return false;
 const tile=rainTiles76.get(x+','+y);
 return tile===undefined?null:'#bj'.includes(tile)||tile==='g'&&!s.rain.gate||tile==='v'&&!damLow82();
}
function rainNear76(point){return Math.abs(point[0]-s.x)+Math.abs(point[1]-s.y)<=1}
function rainDiam76(x,y,r,fill,stroke){
 g.fillStyle=fill;g.beginPath();g.moveTo(x-r,y);g.lineTo(x,y-r*.52);g.lineTo(x+r,y);g.lineTo(x,y+r*.52);g.closePath();g.fill();
 if(stroke){g.strokeStyle=stroke;g.lineWidth=.8;g.stroke()}
}
function rainGround76(){
 rainVisible76=[];
 if(!rainEnabled76())return;
 const left=camera.x-c.width/(2*camera.k)-55,right=2*camera.x-left,
       top=camera.y-c.height/(2*camera.k)-32,bottom=2*camera.y-top;
 const xs=[],ys=[];
 for(const a of [left,right])for(const b of [top,bottom]){
   xs.push(( (a-450)/25+(b-285)/13 )/2);
   ys.push(( (b-285)/13-(a-450)/25 )/2);
 }
 let tiles=[];
 for(let cy=Math.max(rainBounds76[2],Math.floor(Math.min(...ys)/5));cy<=Math.min(rainBounds76[3],Math.floor(Math.max(...ys)/5));cy++)
   for(let cx=Math.max(rainBounds76[0],Math.floor(Math.min(...xs)/5));cx<=Math.min(rainBounds76[1],Math.floor(Math.max(...xs)/5));cx++)
     for(const [x,y,t] of rainChunks76.get(cx+','+cy)||[]){
       const [a,b]=iso(x,y);
       if(a>=left&&a<=right&&b>=top&&b<=bottom)tiles.push([x,y,wardOpen120(x,y)?'p':t,a,b]);
     }
 const over=!zoomed,low=damLow82(),drained=s.rain.ending==='drain',lanterns=s.rain.ending==='lanterns';
 rainVisible76=tiles.filter(v=>v[2]==='#'||v[2]==='b'||v[2]==='g'&&!s.rain.gate);
 for(const [x,y,t,a,b] of tiles){
   const n=(x*19+y*13)%3;
   const shade=t==='v'?(low?'#ba9b69':'#256180'):t==='j'?(low?'#3c6475':'#214963'):t==='q'?'#66687e':t==='s'?'#535567':t==='c'?'#72544b':t==='i'?'#253844':t==='l'?'#50555d':t==='k'?'#646b57':t==='h'?'#514445':t==='u'?'#29464d':t==='d'?'#505350':t==='a'?'#55736c':t==='m'?(drained?'#626c59':'#23465c'):
    t==='r'?['#465362','#425061','#47576a'][n]:t==='f'?['#54464a','#62494a','#565052'][n]:
    t==='b'||t==='#'?'#31383e':t==='g'&&!s.rain.gate?'#273440':
    t==='e'||t==='g'?'#8a8770':lanterns&&y>15&&x<22?'#a07650':'#626c69';
   rainDiam76(a,b,25.9,shade,over?null:'#93b5bd26');
   if(wardTile120(x,y)&&!over)drawWardTile120(a,b);
   if(!over&&t==='h'){
     g.strokeStyle='#c59770';g.lineWidth=1.5;g.beginPath();
     for(const j of [-4,4]){g.moveTo(a-17,b-8+j);g.lineTo(a+17,b+8+j)}g.stroke();
   }
   if(t==='v'||t==='j'){
     g.strokeStyle=t==='v'&&low?'#f7d894af':'#86cced90';g.lineWidth=1.3;g.beginPath();
     if(t==='v'&&low){g.moveTo(a-15,b);g.lineTo(a+15,b)}
     else{g.moveTo(a-13,b-2);g.lineTo(a+11,b-2);g.moveTo(a-7,b+3);g.lineTo(a+6,b+3)}
     g.stroke();
   }
   if(!over&&t==='q'){
     g.strokeStyle='#c2b5dc6e';g.beginPath();g.moveTo(a-17,b-1);g.lineTo(a,b+7);g.lineTo(a+17,b-1);g.stroke();
   }
   if(!over&&t==='c'){
     g.strokeStyle='#e99c6e8f';g.lineWidth=1.2;g.beginPath();
     for(const j of [-7,0,7]){g.moveTo(a-12,b-3+j);g.lineTo(a+12,b+3+j)}
     g.stroke();
     if((x+y)%3===0)ellipse(a+14,b-4,2.5,2.5,'#ffb479');
   }
   if(!over&&t==='i'){
     g.strokeStyle='#709e9a80';g.lineWidth=1;g.beginPath();
     g.moveTo(a-13,b+2);g.quadraticCurveTo(a,b-14,a+13,b+2);g.stroke();
   }
   if(over||quality==='low'||t==='h')continue;
   if(t==='u'){
     g.strokeStyle='#86b6af75';g.beginPath();g.moveTo(a-13,b+2);g.lineTo(a+12,b-3);g.stroke();
   }else if(t==='m'&&!drained){
     g.strokeStyle='#92c3ca57';g.beginPath();g.moveTo(a-11,b-2);g.lineTo(a+12,b-2);g.moveTo(a-6,b+3);g.lineTo(a+8,b+3);g.stroke();
   }else if(t==='p'||t==='e'||t==='g'){
     g.strokeStyle='#d2c3a04d';g.lineWidth=1;g.beginPath();g.moveTo(a-14,b+1);g.lineTo(a+4,b-8);g.moveTo(a-3,b+6);g.lineTo(a+14,b-3);g.stroke();
   }
   if(lanterns&&y>15&&x<22&&t==='p'&&(x+y)%3===0){
     ellipse(a+9,b-11,4,5,'#ffb75a');ellipse(a+9,b+3,10,3,'#ec933e72');
   }
 }
}
let rainVisible76=[];
function rainStructures76(objects){
 if(!rainEnabled76())return;
 if(archAvailable110())objects.push(archClue110);
 if(s.archWeapon&&!s.echo&&!s.moon&&!s.hunts?.run&&!s.rain.run)objects.push(archWeaponRack130);
 for(const [x,y,t] of rainVisible76)objects.push({x,y,rainBlock:t});
 for(const [key,[x,y,name]] of Object.entries(rainMap76.sites)){
  if(key.startsWith('lantern_')){
    const d=s.rain.lantern94;
    const final={street:'lantern_cart',roof:'lantern_roof_end',tunnel:'lantern_tunnel_end'}[d?.outcome];
    const ferry=d?.service?.kind==='ferry'&&(key===d.service.point||key===d.service.destination);
    if(!d||key!=='lantern_board'&&key!==d.task?.point&&key!==final&&!ferry)continue;
  }
  if(key==='bazaar_bell'&&!s.rain.won.includes('storm'))continue;
  if(key.startsWith('canal_track_')&&Number(key.at(-1))!==(s.rain.canals83?.trail??-1)+1)continue;
  objects.push({x,y,rainKey:key,rainName:name});
 }
 for(const t of s.rain.gear78?.trails||[]){
  if(t.step<t.total)objects.push({x:t.point[0],y:t.point[1],rainKey:'scout-'+t.key,rainName:'Пушок · '+t.landmark});
 }
 for(const [key,[x,y,name]] of Object.entries(rainMap76.foes)){
  if(!s.rain.won.includes(key))objects.push({x,y,rainKey:key,rainName:name,rainEnemy:true});
 }
}
function rainActor76(o,x,y){
 if(o.arch110){drawArchClue110(o,x,y);drawWardClue120(x,y);return true}
 if(!o.rainBlock&&!o.rainKey)return false;
 const limitX=c.width/(2*camera.k)+75,limitY=c.height/(2*camera.k)+115;
 if(Math.abs(x-camera.x)>limitX||Math.abs(y-camera.y)>limitY||!zoomed&&o.rainKey)return true;
 if(o.rainBlock){
   if(drawCityDressing120(o,x,y))return true;
   const t=o.rainBlock,h=t==='#'?30:t==='g'?25:40;
   g.fillStyle=t==='g'?'#263b49':'#263036';
   g.beginPath();g.moveTo(x-23,y);g.lineTo(x,y+12);g.lineTo(x,y+12-h);g.lineTo(x-23,y-h);g.fill();
   g.fillStyle=t==='b'?'#55414a':'#43525b';
   g.beginPath();g.moveTo(x,y+12);g.lineTo(x+23,y);g.lineTo(x+23,y-h);g.lineTo(x,y+12-h);g.fill();
   rainDiam76(x,y-h,23.5,t==='b'?'#745758':'#5c6872','#a5b3b051');
   if(t==='g'){
     g.strokeStyle='#98b0aa';g.beginPath();for(let j=0;j<4;j++){g.moveTo(x-17+j*11,y-20);g.lineTo(x-17+j*11,y+2)}g.stroke();
   }else if(t==='b'){
     g.fillStyle='#ffcb789f';g.fillRect(x+6,y-23,5,7);
   }
   if(wardTile120(o.x,o.y))drawWardSeal120(x,y);
   return true;
 }
 if(o.rainKey.startsWith('lantern_')){
   const outcome=s.rain.lantern94?.outcome;
   if(outcome==='tunnel'&&o.rainKey.startsWith('lantern_ferry_')){
     rainDiam76(x,y,20,'#46879a','#a4d8d6');
     g.strokeStyle='#e2c093';g.lineWidth=2;g.strokeRect(x-11,y-6,21,6);
     ellipse(x+8,y-7,4,4,'#ffe1a0');
   }else if(outcome==='street'&&o.rainKey==='lantern_cart'){
     for(const a of [-14,0,14]){g.fillStyle='#755341';g.fillRect(x+a-5,y-12,9,10);ellipse(x+a,y-18,5,6,'#ffd57b');ellipse(x+a,y-17,10,8,'#ffb66141')}
   }else if(outcome==='roof'&&o.rainKey==='lantern_roof_end'){
     g.strokeStyle='#ad8865';g.lineWidth=2;g.strokeRect(x-3,y-31,6,30);
     ellipse(x,y-33,8,7,'#a4edd8');ellipse(x,y-33,14,10,'#77c8b33f');
   }else{
     rainDiam76(x,y,12,'#604335','#d38d5e');
     ellipse(x,y-15,4,6,'#ffe4a0');ellipse(x,y-15,10,9,'#ffb66138');
   }
 }else if(o.rainKey.startsWith('scout-')){
   ellipse(x,y,11,4,'#1c3238');
   rainDiam76(x,y-13,9,'#a9ddd1','#d8fff1');
   ellipse(x,y-13,2,2,'#273d49');
 }else if(o.rainEnemy){
   const kind=rainMap76.foes[o.rainKey][4];
   const color={scout:'#bf7854',sling:'#d8a560',eel:'#5099af',shell:'#a55549',siren:'#9780b4',warden:'#468783',storm:'#8572b8',railhound: '#977258',canal_maw:'#5b9c9b',smoke_lurker:'#716786'}[kind];
   beast(x,y,color,kind==='eel'||kind==='shell'?'boar':'wolf',-1);
   if(kind==='canal_maw'){
     rainDiam76(x,y+3,18,'#2e5e66','#73bfb3');
     g.strokeStyle='#7ce0cb';g.lineWidth=2;g.beginPath();g.moveTo(x-16,y-16);g.lineTo(x-6,y-23);g.lineTo(x+10,y-20);g.stroke();
     ellipse(x-27,y-24,3,2,'#d4ffcd');
   }
   if(kind==='railhound'){
     g.strokeStyle='#c7a375';g.lineWidth=2;g.beginPath();g.moveTo(x-3,y-25);g.lineTo(x+12,y-19);g.lineTo(x+15,y-11);g.stroke();
     ellipse(x-27,y-27,3,2,'#ffb34e');
   }
 }else if(o.rainKey==='depot_platform'||o.rainKey==='depot_underpass'){
   g.fillStyle='#182a31';g.fillRect(x-9,y-33,18,30);
   g.strokeStyle='#967860';g.strokeRect(x-9,y-33,18,30);
   ellipse(x,y-23,5,5,o.rainKey==='depot_platform'?'#ffc677':'#82c8bc');
 }else if(o.rainKey.startsWith('canal_track_')){
   ellipse(x,y,11,4,'#1c3238');
   rainDiam76(x,y-12,9,'#a9ddd1','#d8fff1');
   ellipse(x,y-12,2.5,2.5,'#273d49');
 }else if(o.rainKey==='spire_guide'){
   cat(x,y,'#b3a5ba','npc',1);
   ellipse(x+8,y-16,3,3,'#f5c69c');
 }else if(o.rainKey==='spire_signal'){
   const light=s.rain.spire_light?.color;
   rainDiam76(x,y,22,'#363846','#b099c4');
   g.strokeStyle='#a89bb4';g.lineWidth=3;g.beginPath();g.moveTo(x-15,y-4);g.lineTo(x-8,y-58);g.lineTo(x+8,y-58);g.lineTo(x+15,y-4);g.stroke();
   rainDiam76(x,y-58,15,'#4d4861','#c4b8db');
   ellipse(x,y-65,6,6,light||'#787489');
   if(light){
     ellipse(x,y-65,21,15,light+'42');
     g.strokeStyle=light+'ab';g.lineWidth=1.5;
     const direction=s.rain.spire_light.faction==='ferry'?1:-1;
     const length=s.rain.spire_light.faction==='watch'?16:48;
     for(let i=0;i<3;i++){g.beginPath();g.moveTo(x,y-66);g.lineTo(x+direction*(length+i*5),y-84-i*5);g.stroke()}
   }
 }else if(o.rainKey==='canal_market'){
   g.save();g.translate(x,y);
   const traded=characterPack.draw(g,'trader',1,'idle',reduced?0:clock,52);
   g.restore();
   if(!traded)cat(x,y,'#b99178','npc',1);
   rainDiam76(x+15,y-7,10,'#b69465','#edc47a');
 }else if(o.rainKey==='dam_winch'){
   cat(x,y,'#b68b53','npc',1);
   g.strokeStyle='#d5bc8e';g.lineWidth=2;g.beginPath();g.arc(x+19,y-19,9,0,Math.PI*2);g.stroke();
 }else if(o.rainKey==='dam_relay'){
   g.fillStyle='#594431';g.fillRect(x-9,y-22,18,17);
   g.strokeStyle='#dec58e';g.strokeRect(x-9,y-22,18,17);
   ellipse(x,y-27,3,4,'#ffc682');
 }else if(o.rainKey==='depot_office'){
   cat(x,y,'#8a8067','npc',1);
 }else if(o.rainKey==='merchant'){
   cat(x,y,'#b99462','npc',1);
 }else if(o.rainKey==='roof'){
   // An open bronze watchtower against the low slate roofs.
   g.strokeStyle='#c2a787';g.lineWidth=3;g.beginPath();g.moveTo(x-15,y);g.lineTo(x-15,y-42);
   g.moveTo(x+14,y);g.lineTo(x+14,y-42);g.moveTo(x-15,y-7);g.lineTo(x+14,y-25);g.stroke();
   rainDiam76(x,y-42,24,'#354362','#92a5b979');ellipse(x,y-29,3,5,'#ffb56f');
 }else if(o.rainKey==='market'){
   // Waxed cloth and its reflection make the flooded district distinct.
   if(s.rain.ending!=='drain')ellipse(x,y+3,23,6,'#72b6c285');
   g.strokeStyle='#a38c73';g.lineWidth=2;g.beginPath();g.moveTo(x-16,y);g.lineTo(x-16,y-26);
   g.moveTo(x+16,y);g.lineTo(x+16,y-26);g.stroke();
   rainDiam76(x,y-26,24,'#617c74','#cdb68e');rainDiam76(x-2,y-31,20,'#a16c60','#d7ae91');
   g.fillStyle='#be9169';g.fillRect(x-13,y-14,26,6);
 }else if(o.rainKey==='forge'){
   ellipse(x,y,24,7,'#3b3940');
   g.fillStyle='#4f3e43';g.fillRect(x+6,y-45,13,39);
   g.fillStyle='#827073';g.fillRect(x+4,y-48,17,5);
   g.fillStyle='#2e3037';g.fillRect(x-18,y-20,31,17);
   g.fillStyle='#ffd385';g.fillRect(x-14,y-17,15,7);
   ellipse(x-7,y-14,14,7,'#ed6f4080');
 }else{
   ellipse(x,y,16,6,'#21313e');
   g.strokeStyle='#e2b474';g.lineWidth=2;g.beginPath();g.moveTo(x,y+1);g.lineTo(x,y-20);g.stroke();
   rainDiam76(x,y-21,10,o.rainKey==='cache'?'#cca35a':'#edc688','#fff2c177');
 }
 points.push({name:o.rainName,o,a:x,b:y});
 return true;
}
function rainWeather76(){
 if(!rainEnabled76()||!s.rain.quarter||reduced||quality==='low'||!zoomed)return;
 const w=c.width/camera.k,h=c.height/camera.k,left=camera.x-w/2,top=camera.y-h/2;
 g.save();g.strokeStyle=s.rain.ending==='lanterns'?'#e7be7e60':'#8facc06c';g.lineWidth=.75;g.beginPath();
 for(let i=0;i<30;i++){
   const k=(i*.123+clock*.00077)%1,x=left+((i*.713+k*.05)%1)*w,y=top+k*h;
   g.moveTo(x,y);g.lineTo(x+5,y+18);
 }
 g.stroke();g.restore();
}
function rainOpen76(key=''){
 if(!rainEnabled76())return;
 cancelStep();rainFocus76=key;rainStamp76='';rainNote76='';
 if(key.startsWith('scout-'))rainJournalOpen78=true;
 if(!$('rain76').open)$('rain76').showModal();
 rainRender76();
}
function rainNavigate76(p){
 $('rain76').close();navigateTo(p[0],p[1]);
}
function rainDock76(){
 const b=$('rainOpen76');
 b.hidden=!rainEnabled76();
 if(b.hidden)return;
 $('rainTitle76').textContent=s.rain.quarter==='spire'?'Световой шпиль':s.rain.quarter==='canals'?'Нижние каналы':s.rain.quarter==='dam'?'Плотина Чёрного дождя':s.rain.quarter==='depot'?'Заброшенное депо':'Город под чёрным дождём';
 b.textContent=s.rain.run?'Вернуться к поединку':s.rain.quarter==='depot'?'Заброшенное депо':s.rain.label?'Город · '+s.rain.label:'Город под чёрным дождём';
 rainRender76();
}
async function rainAct76(a){
 if(rainBusy76)return;
 rainBusy76=true;rainNote76='';rainRender76();
 try{
   if(!await act(a))rainNote76=$('msg').textContent||'Действие не принято.';
   else if(a.kind==='rain_turn'){
     const m=s.rain.run;
     dojoSound72(a.move==='counter'?'riposte':a.move==='guard'?'parry':a.move==='strike'?'strike':a.move);
     if(m?.result)rainNote76=m.result==='won'?(m.practice?'Победа в тренировке.':'Победа. Награда записана.'):'Поражение. Здоровье в мире не изменилось.';
   }else if(a.kind==='rain_lever')rainNote76='Шлюз открыт. Через него теперь можно пройти.';
   else if(a.kind==='rain_cache')rainNote76='Тайник найден: 12 монет и трава.';
   else if(a.kind==='rain_merchant')rainNote76=a.op==='talk'?'Рябь: «Мимо дозора ведёт лестница. Шлюз открывается изнутри».':'Зелье получено.';
   else if(a.kind==='rain_choice')rainNote76='Твой выбор изменил рынок.';
   else if((a.kind.startsWith('depot81_')||a.kind.startsWith('dam82_')||a.kind.startsWith('canal83_')||a.kind.startsWith('spire84_')||a.kind.startsWith('lantern94_')))rainNote76=s.events.at(-1)||'';
   else if(a.kind.startsWith('gear78_'))rainNote76=s.events.at(-1)||'';
 }finally{rainBusy76=false;rainRender76()}
}
function rainRender76(){
 const dlg=$('rain76');
 if(!dlg?.open||!rainEnabled76())return;
 const data=s.rain,m=data.run,root=$('rainBody76');
 const sig=JSON.stringify([data,s.x,s.y,s.coins,rainBusy76,rainNote76,rainFocus76]);
 if(sig===rainStamp76)return;
 const scroll=dlg.scrollTop,focus=root.contains(document.activeElement)?document.activeElement?.dataset.rainKey:'';
 rainStamp76=sig;root.replaceChildren();
 $('rainNotice76').textContent=rainNote76;
 function button(host,label,key,fn,disabled=false){
   const b=regionButton(host,label,fn,'huntGold');
   b.dataset.rainKey=key;b.disabled=disabled||rainBusy76;
   return b;
 }
 const actBtn=(host,label,kind,more={},disabled=false,key=kind)=>button(host,label,key,()=>rainAct76({kind,...more}),disabled);
 if(m){
   info(root,m.name,'h3');info(root,m.practice?'Тренировка · без опыта и монет':'Личный поединок · прохожие не вмешиваются','small');
   if(m.approach)info(root,({front:'Подход: улица',roof:'Подход: крыша',tunnel:'Подход: тоннель'})[m.approach],'small');
   const ready=data.gear78?.sets.find(g=>g.key===m.gear78);
   if(ready)info(root,ready.name+' · '+ready.detail,'small');
   const bars=info(root,'','div');bars.className='arenaBars73';
   for(const [name,value,max] of [['Ты',m.hero,46],[m.name,m.hp,m.max_hp]]){
     const n=info(bars,'','div');info(n,name+' · '+value+'/'+max,'strong');
     const bar=info(n,'','progress');bar.value=value;bar.max=max;bar.setAttribute('aria-label',name);
   }
   if(m.log)info(root,m.log,'p');
   const ticket={run:m.id,rev:m.rev};
   if(m.result){info(root,m.result==='won'?'Победа':'Поединок проигран','h3');actBtn(root,'Вернуться в город','rain_leave',ticket)}
   else{
     const f=m.forecast;
     info(root,'Ход '+(m.rev+1)+(m.foe==='storm'?' · Фаза '+m.phase+'/2':''),'small');
     info(root,f.label,'strong');info(root,f.hint,'small');
     const board=info(root,'','div');board.className='rainLanes76';
     for(let i=0;i<3;i++){
       const tile=info(board,['Левая','Центр','Правая'][i],'div');
       if(f.tiles.includes(i))tile.dataset.danger='true';
       info(tile,(i===m.lane?'Ты ':'')+(f.tiles.includes(i)?'Опасно':'Без угрозы'),'small');
     }
     const row=info(root,'','div');row.className='rainButtons76';
     for(const p of m.moves)actBtn(row,p.label,'rain_turn',{...ticket,move:p.key},!p.allowed,p.key);
     actBtn(root,'Покинуть поединок','rain_leave',ticket);
   }
 }else{
   info(root,data.label||'На краю Колыбели тянется дорога к городу. Входы открыты без квеста.','p');
   const nav=info(root,'','div');nav.className='rainButtons76';
   const entries=rainMap76.entries;
   for(const [key,label] of [['west','Старая арка'],['north','Северная лестница'],['gate','Шлюз']]){
     if(key==='gate'&&!data.gate)continue;
     button(nav,label,'nav-'+key,()=>rainNavigate76(entries[key]));
   }
   if(data.quarter){
     button(root,'Вылазка: насосная под рынком','go-expedition',openExp77);
     info(root,'Входы: '+(data.entries.join(' · ')||'ещё не отмечены')+' · Районы: '+data.quarters.filter(q=>!['depot','dam','canals','spire'].includes(q)).length+'/3','small');
     const routes=info(root,'','div');routes.className='rainButtons76';
     for(const k of ['roof','market','forge']){
       const p=rainMap76.sites[k];button(routes,p[2],'quarter-'+k,()=>rainNavigate76(p));
     }
     if(data.quarter==='depot'){
       info(root,'Депо · дорога обратно открыта','h3');
       info(root,'Со стороны перрона видны рельсы. Под ними проходит спокойный грузовой обход. Оба ведут к дальнему складу.','p');
       const tracks=info(root,'','div');tracks.className='rainButtons76';
       for(const k of ['depot_platform','depot_underpass','depot_manifest']){
         const p=rainMap76.sites[k];button(tracks,p[2],'quarter-'+k,()=>rainNavigate76(p));
       }
     }
     if(['forge','depot','dam'].includes(data.quarter)){
       button(routes,'Восточные ворота · Депо','quarter-depot',()=>rainNavigate76(rainMap76.sites.depot_junction));
     }
     if(data.depot81?.cargo==='held'){
       button(root,'Отнести ящик Золе','carry-depot',()=>rainNavigate76(rainMap76.sites.depot_office));
     }
     const story=data.lantern94;
     if(story){
       const box=info(root,'','section');box.className='rainRow76';box.dataset.lantern94='';
       info(box,story.title,'h3');
       const d={rev:story.rev};
       const go=(key,label)=>button(box,label,'lantern-go-'+key,()=>rainNavigate76(rainMap76.sites[key]));
       if(story.ending){
         info(box,story.ending[0],'strong');info(box,story.ending[1],'p');
         const service=story.service;
         if(service?.sold)info(box,'Твоя лечебная трава уже куплена.','small');
         else if(service&&!service.near)go(service.point,rainMap76.sites[service.point][2]);
         else if(service?.kind==='market'){
           actBtn(box,'Купить лечебную траву · '+service.price+' монет','lantern94_use',{...d,service:'market'},s.coins<service.price,'lantern-market');
         }else if(service?.kind==='ferry'){
           const place=service.destination.endsWith('_east')?'к кузнице':'к затвору';
           actBtn(box,'Переплыть '+place+' · бесплатно','lantern94_use',{...d,service:'ferry'},false,'lantern-ferry');
         }
       }
       else if(story.task){
         const q=story.task;
         info(box,q.hint,'p');info(box,'Шаг '+q.number+'/'+q.total,'small');
         if(q.near)q.choices.forEach((label,choice)=>actBtn(box,label,'lantern94_act',{...d,choice},false,'lantern-choice-'+choice));
         else go(q.point,rainMap76.sites[q.point][2]);
         if(story.board)actBtn(box,'Сменить маршрут','lantern94_reset',d);
         else go('lantern_board','Вернуться к каравану');
       }else{
         info(box,'Телега застряла у ливневого шлюза. Как проведёшь груз?','p');
         if(!story.board)go('lantern_board','К каравану Медных фонарей');
         else for(const route of story.routes){
           actBtn(box,route.label,'lantern94_choose',{...d,route:route.key},false,'lantern-route-'+route.key);
           info(box,route.consequence,'small');
         }
       }
     }
     const dam=data.dam82;
     if(dam&&(['depot','dam'].includes(data.quarter)||data.depot81?.cargo==='delivered')){
       const box=info(root,'','section');box.className='rainRow76';
       info(box,'Плотина Чёрного дождя','h3');
       info(box,dam.water==='low'?'Вода спала. Нижний брод открыт для всех.':'Вода высокая. Нижний брод затоплен, верхний мост открыт.','p');
       const walk=info(box,'','div');walk.className='rainButtons76';
       if(dam.stage==='none'&&data.depot81.cargo==='delivered')button(walk,'К Золе за запчастями','dam-office',()=>rainNavigate76(rainMap76.sites.depot_office));
       if(dam.stage==='loaded')info(box,'Караван: отметь груз на посту за Депо.','small');
       if(dam.stage==='checked')info(box,'Караван: доставь запчасти мастеру у лебёдки.','small');
       const places=['dam_relay','dam_winch','dam_bridge','dam_bank'];
       if(dam.water==='low')places.push('dam_ford');
       for(const key of places){
         const p=rainMap76.sites[key];button(walk,p[2],'quarter-'+key,()=>rainNavigate76(p));
       }
     }
     const canals=data.canals83;
     if(canals){
       const box=info(root,'','section');box.className='rainRow76';
       info(box,'Нижние каналы','h3');
       info(box,dam.water==='low'?'Вода спала. Тоннель открыт, у Канатницы новая поставка.':'Тоннель затоплен. Можно пройти улицей или по крышам.','p');
       const walk=info(box,'','div');walk.className='rainButtons76';
       const places=data.quarter==='canals'?['canal_street','canal_roof','canal_market','canal_exit','canal_entry','spire_entry']:['canal_entry'];
       if(data.quarter==='canals'&&dam.water==='low')places.push('canal_tunnel');
       for(const key of places){
         const p=rainMap76.sites[key];button(walk,p[2],'quarter-'+key,()=>rainNavigate76(p));
       }
       if(data.quarter==='canals'&&canals.trail<2){
         const p=rainMap76.sites['canal_track_'+(canals.trail+1)];
         if(rainNear76(p))actBtn(box,'Пушок: осмотреть след','canal83_track',{step:canals.trail});
         else button(walk,p[2],'canal-track',()=>rainNavigate76(p));
       }else if(data.quarter==='canals')info(box,'Пушок отметил подход с крыши к логову.','small');
     }
     if(data.spire84){
       const world=data.spire84, chapter=info(root,'','section');chapter.className='rainRow76';
       info(chapter,'Акт II · Световой шпиль','h3');
       info(chapter,world.history,'p');
       const nav=info(chapter,'','div');nav.className='rainButtons76';
       for(const key of ['canal_exit','spire_west','spire_north']){
         const p=rainMap76.sites[key];button(nav,p[2],key,()=>rainNavigate76(p));
       }
       if(world.lit){
         info(chapter,world.ending[0],'strong');info(chapter,world.ending[1],'p');
       }else if(!world.faction){
         if(!world.near_guide)button(chapter,'Подойти к Наре','spire-guide',()=>rainNavigate76(rainMap76.sites.spire_guide));
         else{
           info(chapter,'Выбери, кому подать сигнал. После выбора сменить сторону в этой главе нельзя.','small');
           for(const choice of world.choices){
             const row=info(chapter,'','div');info(row,choice.hint,'small');
             actBtn(row,'Выбрать: '+choice.label,'spire84_choose',{faction:choice.key},false,'faction-'+choice.key);
           }
         }
       }else{
         info(chapter,'Сигнал: '+world.name,'strong');
         const task=world.task;
         if(task){
           info(chapter,'Сейчас: '+task.label,'small');
           if(!task.near)button(chapter,'К задаче: '+task.label,'spire-task',()=>rainNavigate76(task.point));
           else if(task.action)actBtn(chapter,task.action,'spire84_task',{step:task.key});
           else info(chapter,'Начни поединок в карточке Ловчего ниже.','small');
         }else if(world.near_signal)actBtn(chapter,'Зажечь сигнальный огонь','spire84_light');
         else button(chapter,'Подняться к огню','spire-signal',()=>rainNavigate76(rainMap76.sites.spire_signal));
       }
     }
     const gear=data.gear78;
     if(gear){
       const journal=info(root,'','details');journal.className='rainJournal78';journal.open=rainJournalOpen78;
       info(journal,'Журнал города · Пушок и комплекты','summary');
       journal.ontoggle=()=>{rainJournalOpen78=journal.open};
       const scout=info(journal,'','div');scout.className='rainCards78';
       for(const t of gear.trails){
         const box=info(scout,'','section');info(box,t.title+' · '+t.step+'/'+t.total,'h3');
         if(t.report)info(box,t.report,'p');
         if(t.step<t.total){
           info(box,'Следующая отметка: '+t.landmark,'small');
           if(t.near)actBtn(box,'Пушок: '+t.landmark,'gear78_scout',{key:t.key},false,'scout-'+t.key);
           else button(box,'К отметке: '+t.landmark,'goto-'+t.key,()=>rainNavigate76(t.point));
         }
       }
       const count=gear.sets.flatMap(g=>g.items).filter(i=>['owned','equipped'].includes(i.state)).length;
       info(journal,'Коллекция · '+count+'/6 выковано','h3');
       info(journal,'Бонус за две надетые вещи. Только в личных боях Города; на арене не действует.','small');
       if(!gear.near_forge)button(journal,'Подойти к Старой кузнице','gear-forge',()=>rainNavigate76(gear.forge));
       for(const g of gear.sets){
         const box=info(journal,'','section');box.className='rainSet78';
         box.dataset.active=String(g.key===gear.active);
         info(box,g.name+(g.key===gear.active?' · действует':''),'h3');info(box,g.detail,'small');
         for(const i of g.items){
           const row=info(box,'','div');row.className='rainPiece78';
           const labels=info(row,'','div');
           info(labels,i.name+' · '+({weapon:'оружие',armor:'броня',accessory:'аксессуар'}[i.slot]),'strong');
           info(labels,i.state==='locked'?i.clue:i.state==='equipped'?'Надето':i.state==='owned'?'В сумке':'Чертёж найден','small');
           if(i.state==='owned')actBtn(row,'Надеть: '+i.name,'gear78_equip',{key:i.key},false,'equip-'+i.key);
           if(i.state==='ready')actBtn(row,'Выковать: '+i.name+' · '+i.cost,'gear78_craft',{key:i.key},!gear.near_forge||s.coins<i.cost,'craft-'+i.key);
         }
       }
     }
     const list=Object.entries(rainMap76.sites).filter(([k,p])=>['merchant','cache','sluice','bazaar_bell','depot_manifest','depot_office','dam_relay','dam_winch','canal_market'].includes(k))
         .concat(Object.entries(rainMap76.foes));
     list.sort(([a,p],[b,q])=>Number(b===rainFocus76)-Number(a===rainFocus76)||
               (Math.abs(s.x-p[0])+Math.abs(s.y-p[1]))-(Math.abs(s.x-q[0])+Math.abs(s.y-q[1])));
     for(const [k,p] of list){
       const foe=Object.hasOwn(rainMap76.foes,k),near=rainNear76(p);
       const replay=foe&&data.won.includes(k);
       if(replay&&!near||k==='bazaar_bell'&&!data.won.includes('storm'))continue;
       if(!near&&k!==rainFocus76&&Math.abs(s.x-p[0])+Math.abs(s.y-p[1])>5)continue;
       const box=info(root,'','section');box.className='rainRow76';
       info(box,p[2],'strong');
       if(!near){button(box,'Подойти: '+p[2],'approach-'+k,()=>rainNavigate76(p));continue}
       if(foe){
         const locked=k==='storm'&&!(data.won.includes('siren')&&data.won.includes('warden'));
         if(locked)info(box,'Сначала найди Сирену и Сторожа шлюзов.','small');
         if(k==='canal_maw'&&canals){
           for(const route of canals.approaches){
             const row=info(box,'','div');info(row,route.hint,'small');
             actBtn(row,(replay?'Тренировка: ':'')+route.label,'rain_engage',{foe:k,practice:replay,approach:route.key},!route.ready,k+'-'+route.key);
           }
         }else actBtn(box,(replay?'Тренировка: ':'Сразиться: ')+p[2],'rain_engage',{foe:k,practice:replay},locked,k);
       }else if(k==='depot_manifest'){
         const cargo=data.depot81.cargo;
         if(cargo!=='none')info(box,'Груз уже забран.','small');
         else actBtn(box,'Забрать груз','depot81_take',{},!data.won.includes('railhound'));
       }else if(k==='depot_office'){
         if(data.spire_memory)info(box,data.spire_memory[0],'small');
         if(data.depot81.cargo==='delivered'){
           if(data.dam82?.stage==='none')actBtn(box,'Взять запчасти для плотины','dam82_accept');
           else info(box,data.dam82?.stage==='done'?'Зола: «Дорога к дальнему берегу теперь короче».':'Зола: «Держись старой дороги через Депо».','small');
         }
         else if(data.depot81.cargo==='held')actBtn(box,'Сдать груз Золе','depot81_deliver');
         else info(box,'Зола: «За восточными воротами пропал груз. Ищи у дальнего склада».','small');
       }else if(k==='canal_market'&&canals){
         if(data.spire_memory)info(box,data.spire_memory[1],'small');
         if(canals.bought)info(box,'Зелье уже куплено.','small');
         else actBtn(box,'Купить зелье · '+canals.price+' монет','canal83_trade',{price:canals.price},s.coins<canals.price);
       }else if(k==='dam_relay'){
         if(dam?.stage==='loaded')actBtn(box,'Отметить груз на посту','dam82_relay');
         else info(box,'Смотритель: «Сюда везут запчасти от Золы».','small');
       }else if(k==='dam_winch'){
         if(dam?.stage==='checked')actBtn(box,'Передать запчасти мастеру','dam82_finish');
         else info(box,dam?.water==='low'?'Мастер: «Лебёдка работает. Брод открыт».':'Мастер: «Пока лебёдка стоит, пользуйся верхним мостом».','small');
       }else if(k==='sluice'){
         actBtn(box,data.gate?'Шлюз открыт':'Открыть шлюз','rain_lever',{},data.gate);
       }else if(k==='cache'){
         actBtn(box,data.cache?'Тайник пуст':'Открыть тайник','rain_cache',{},data.cache);
       }else if(k==='merchant'){
         actBtn(box,'Поговорить с Рябью','rain_merchant',{op:'talk'},false,'merchant-talk');
         if(data.merchant)actBtn(box,data.aid?'Зелье куплено':'Зелье · 8 монет','rain_merchant',{op:'buy'},data.aid||s.coins<8,'merchant-buy');
       }else if(k==='bazaar_bell'){
         if(data.ending)info(box,data.ending==='drain'?'Рынок осушен.':'На рынке горят фонари.','small');
         else{
           actBtn(box,'Осушить рынок','rain_choice',{value:'drain'},false,'drain');
           actBtn(box,'Зажечь фонари','rain_choice',{value:'lanterns'},false,'lanterns');
         }
       }
     }
   }
 }
 dlg.scrollTop=scroll;
 if(focus)Array.from(root.querySelectorAll('button')).find(b=>!b.disabled&&b.dataset.rainKey===focus)?.focus({preventScroll:true});
}
