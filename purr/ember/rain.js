const rainTiles76=new Map(rainMap76.tiles.map(([x,y,k])=>[x+','+y,k]));
const rainChunks76=new Map();
for(const [x,y,tile] of rainMap76.tiles){
 const k=Math.floor(x/5)+','+Math.floor(y/5);
 if(!rainChunks76.has(k))rainChunks76.set(k,[]);
 rainChunks76.get(k).push([x,y,tile]);
}
let rainStamp76='',rainBusy76=false,rainNote76='',rainFocus76='';
function rainEnabled76(){return !practice&&s?.region==='cradle'&&!!s.rain}
function rainSolid76(zone,x,y){
 if(zone!=='cradle'||!rainEnabled76())return null;
 const tile=rainTiles76.get(x+','+y);
 return tile===undefined?null:tile==='#'||tile==='b'||tile==='g'&&!s.rain.gate;
}
function rainNear76(point){return Math.abs(point[0]-s.x)+Math.abs(point[1]-s.y)<=1}
function rainDiam76(x,y,r,fill,stroke){
 g.fillStyle=fill;g.beginPath();g.moveTo(x-r,y);g.lineTo(x,y-r*.52);g.lineTo(x+r,y);g.lineTo(x,y+r*.52);g.closePath();g.fill();
 if(stroke){g.strokeStyle=stroke;g.lineWidth=.8;g.stroke()}
}
function rainGround76(){
 rainVisible76=[];
 if(!rainEnabled76())return;
 const [wx,wy]=iso(19.5,17);
 const left=camera.x-c.width/(2*camera.k)-55,right=2*camera.x-left,
       top=camera.y-c.height/(2*camera.k)-32,bottom=2*camera.y-top;
 if(wx<left-480||wx>right+480||wy<top-290||wy>bottom+290)return;
 const xs=[],ys=[];
 for(const a of [left,right])for(const b of [top,bottom]){
   xs.push(( (a-450)/25+(b-285)/13 )/2);
   ys.push(( (b-285)/13-(a-450)/25 )/2);
 }
 let tiles=[];
 for(let cy=Math.max(1,Math.floor(Math.min(...ys)/5));cy<=Math.min(4,Math.floor(Math.max(...ys)/5));cy++)
   for(let cx=Math.max(1,Math.floor(Math.min(...xs)/5));cx<=Math.min(5,Math.floor(Math.max(...xs)/5));cx++)
     for(const [x,y,t] of rainChunks76.get(cx+','+cy)||[]){
       const [a,b]=iso(x,y);
       if(a>=left&&a<=right&&b>=top&&b<=bottom)tiles.push([x,y,t,a,b]);
     }
 const over=!zoomed,drained=s.rain.ending==='drain',lanterns=s.rain.ending==='lanterns';
 rainVisible76=tiles.filter(v=>v[2]==='#'||v[2]==='b'||v[2]==='g'&&!s.rain.gate);
 for(const [x,y,t,a,b] of tiles){
   const n=(x*19+y*13)%3;
   const shade=t==='a'?'#55736c':t==='m'?(drained?'#626c59':'#23465c'):
    t==='r'?['#465362','#425061','#47576a'][n]:t==='f'?['#54464a','#62494a','#565052'][n]:
    t==='b'||t==='#'?'#31383e':t==='g'&&!s.rain.gate?'#273440':
    t==='e'||t==='g'?'#8a8770':lanterns&&y>15&&x<22?'#a07650':'#626c69';
   rainDiam76(a,b,25.9,shade,over?null:'#93b5bd26');
   if(over||quality==='low')continue;
   if(t==='m'&&!drained){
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
 for(const [x,y,t] of rainVisible76)objects.push({x,y,rainBlock:t});
 for(const [key,[x,y,name]] of Object.entries(rainMap76.sites)){
  if(key==='bazaar_bell'&&!s.rain.won.includes('storm'))continue;
  objects.push({x,y,rainKey:key,rainName:name});
 }
 for(const [key,[x,y,name]] of Object.entries(rainMap76.foes)){
  if(!s.rain.won.includes(key))objects.push({x,y,rainKey:key,rainName:name,rainEnemy:true});
 }
}
function rainActor76(o,x,y){
 if(!o.rainBlock&&!o.rainKey)return false;
 const limitX=c.width/(2*camera.k)+75,limitY=c.height/(2*camera.k)+115;
 if(Math.abs(x-camera.x)>limitX||Math.abs(y-camera.y)>limitY||!zoomed&&o.rainKey)return true;
 if(o.rainBlock){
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
   return true;
 }
 if(o.rainEnemy){
   const kind=rainMap76.foes[o.rainKey][4];
   const color={scout:'#bf7854',sling:'#d8a560',eel:'#5099af',shell:'#a55549',siren:'#9780b4',warden:'#468783',storm:'#8572b8'}[kind];
   beast(x,y,color,kind==='eel'||kind==='shell'?'boar':'wolf',-1);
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
 b.textContent=s.rain.run?'Вернуться к поединку':s.rain.label?'Город · '+s.rain.label:'Город под чёрным дождём';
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
     if(m?.result)rainNote76=m.result==='won'?'Победа. Награда записана.':'Поражение. Здоровье в мире не изменилось.';
   }else if(a.kind==='rain_lever')rainNote76='Шлюз открыт. Через него теперь можно пройти.';
   else if(a.kind==='rain_cache')rainNote76='Тайник найден: 12 монет и трава.';
   else if(a.kind==='rain_merchant')rainNote76=a.op==='talk'?'Рябь: «Мимо дозора ведёт лестница. Шлюз открывается изнутри».':'Зелье получено.';
   else if(a.kind==='rain_choice')rainNote76='Твой выбор изменил рынок.';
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
   info(root,m.name,'h3');info(root,'Личный поединок · прохожие не вмешиваются','small');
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
     info(root,'Входы: '+(data.entries.join(' · ')||'ещё не отмечены')+' · Районы: '+data.quarters.length+'/3','small');
     const routes=info(root,'','div');routes.className='rainButtons76';
     for(const k of ['roof','market','forge']){
       const p=rainMap76.sites[k];button(routes,p[2],'quarter-'+k,()=>rainNavigate76(p));
     }
     const list=Object.entries(rainMap76.sites).filter(([k,p])=>['merchant','cache','sluice','bazaar_bell'].includes(k))
         .concat(Object.entries(rainMap76.foes));
     list.sort(([a,p],[b,q])=>Number(b===rainFocus76)-Number(a===rainFocus76)||
               (Math.abs(s.x-p[0])+Math.abs(s.y-p[1]))-(Math.abs(s.x-q[0])+Math.abs(s.y-q[1])));
     for(const [k,p] of list){
       const foe=Object.hasOwn(rainMap76.foes,k),near=rainNear76(p);
       if(foe&&data.won.includes(k)||k==='bazaar_bell'&&!data.won.includes('storm'))continue;
       if(!near&&k!==rainFocus76&&Math.abs(s.x-p[0])+Math.abs(s.y-p[1])>5)continue;
       const box=info(root,'','section');box.className='rainRow76';
       info(box,p[2],'strong');
       if(!near){button(box,'Подойти: '+p[2],'approach-'+k,()=>rainNavigate76(p));continue}
       if(foe){
         const locked=k==='storm'&&!(data.won.includes('siren')&&data.won.includes('warden'));
         if(locked)info(box,'Сначала найди Сирену и Сторожа шлюзов.','small');
         actBtn(box,'Сразиться: '+p[2],'rain_engage',{foe:k},locked,k);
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
