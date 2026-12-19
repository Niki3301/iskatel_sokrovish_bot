let realm,locals=[],localBoss=null,supply=0,ladder=[],marketRows=[];
const shades={russet:'',snow:'#dce3da',smoke:'#6d7790',honey:'#daa44d'};
const elements={fire:'Огонь',ice:'Лёд',storm:'Гроза'};
const statusNames={stun:'Оглушение',slow:'Замедление',poison:'Яд',bleed:'Кровотечение',burn:'Ожог'};
const signs={claw:'Рывок · +12',renew:'Опека · щит и лечение',shadow:'Уход в тень',mystic:'Поток · +5 и энергия',tracker:'Засада · щит и +4',alchemy:'Противоядие',artisan:'Полевой ремонт',beast:'Бешенство · +16',lord:'Приказ · запасной блок',anomaly:'Разлом · щит и +6'};
const habits={spare:'Пощада',hunt_wild:'Охота',rescue:'Спасение',guard:'Защита',attack:'Напор',help:'Забота',make:'Мастерство',fish:'Терпение',donate:'Щедрость',steal:'Хитрость',sway:'Влияние',scout:'Любопытство',leave:'Независимость',wardens:'Верность',wanderers:'Свобода'};
const closeTo=(x,y)=>Math.abs(s.x-x)+Math.abs(s.y-y)<=1;
function regionButton(parent,label,fn,cls=''){
 const b=document.createElement('button');b.textContent=label;b.className=cls;
 b.onclick=typeof fn==='function'?fn:()=>act(fn);parent.append(b);return b;
}
function info(parent,message,tag='p'){
 const el=document.createElement(tag);el.textContent=message;parent.append(el);return el;
}
function navigateTo(x,y){
 if(s.embers.lane!==null){tab('play');return}
 tab('play');releaseKeys();target={x,y};follow();
}
function tile(slot,boss=false){
 const el=document.createElement('span');el.className=boss?'bestiary':'villager';
 const cols=boss?4:6;
 el.style.backgroundPosition=(slot%cols*100/(cols-1))+'% '+(Math.floor(slot/cols)*100/(boss?3:2))+'%';
 return el;
}
async function loadRealm(){
 if(typeof practiceWorld!=='undefined')realm=practiceWorld;
 else{
  const r=await fetch('ember/world.json');
  if(!r.ok)throw Error('World data unavailable');
  realm=await r.json();
 }
 for(const n of realm.people.slice(5)){
  cast.push({...n,hz:240+n.id%7*48,notes:[1,1+n.id%4*.09,.9,1.1+n.id%3*.15],lines(v){
   const job=v.jobs[n.id],mat=realm.materials[zones.indexOf(n.zone)];
   if(job==='steal')return [['Я знаю, кто унёс наши запасы. За тобой следили.','Что теперь?'],['Теперь нам придётся просить о помощи соседей.']];
   if(job)return [['Ты сдержал слово. Хочешь знать, что я скрываю?','Слушаю'],[n.secret]];
   return [[n.story,'Чем помочь?'],['Нужен материал «'+mat+'». На западе есть залежи. Если торопишься, оплати работу местных.']];
  }});
 }
}
function refreshRegion(){
 locals=practice?[]:realm.people.filter(n=>n.zone===s.region&&n.id>=5);
 localBoss=realm.bosses.find(b=>b.zone===s.region&&b.id>=9&&!s.rivals.includes(b.key));
}
function addPeople(objects){
 for(const n of locals)objects.push({x:n.x,y:n.y,npc:true,name:n.name,actor:n.id});
 if(localBoss)objects.push({x:-5,y:-5,wolf:true,enemy:localBoss.key,optional:true,name:localBoss.name});
}
function mapExtras(){
 let [x,y]=iso(-6,1);
 if(sheet('scenery')){
   sprite(g,'scenery',6,x,y,40);
   sprite(g,'scenery',5,...iso(0,8),60);
   return;
 }
 g.save();g.translate(x,y);
 ellipse(0,0,20,7,'#25393277');
 for(let i=-1;i<=1;i++){
   const h=i?16:27,a=i*9;
   g.fillStyle=['#7dd9c7','#a2f5e1','#56b7be'][i+1];
   g.beginPath();g.moveTo(a-5,0);g.lineTo(a-6,-h*.7);g.lineTo(a,-h);g.lineTo(a+6,-h*.65);g.lineTo(a+4,0);g.fill();
   g.fillStyle='#17576e88';g.beginPath();g.moveTo(a,0);g.lineTo(a,-h);g.lineTo(a+6,-h*.65);g.lineTo(a+4,0);g.fill();
 }
 g.restore();
 [x,y]=iso(0,8);
 for(let i=-1;i<2;i++){g.fillStyle='#895b33';g.fillRect(x-19,y+i*6,39,5);g.fillStyle='#d2a864';g.fillRect(x-19,y+i*6,39,1)}
 ellipse(x,y-8,3,4,'#e77e54');
}
function routeLink(root,n,title,action){
 const row=document.createElement('div');row.className='location';
 if(n)row.append(n);
 info(row,title,'span');
 regionButton(row,'Идти',action);
 root.append(row);
}
function regionalMenu(){
 const area=$('localMap'),idx=zones.indexOf(s.region);
 area.replaceChildren();
 const count=Object.keys(s.jobs).length;
 if(!practice&&s.hp&&s.first_night!=='danger'){
   const quarry=s.pack.filter(m=>m.hp&&!m.opener&&!packSafe({...s,x:m.x,y:m.y})).sort((a,b)=>distanceTo(a)-distanceTo(b))[0];
   if(quarry)routeLink(area,null,'По следу · '+quarry.name+' · '+distanceTo(quarry)+' кл.',()=>{
     tab('play');releaseKeys();target={x:quarry.x,y:quarry.y,track:quarry.id};follow();
   });
   info(area,'Преследование '+(s.pursuit||0)+'/9 · отдых у костра сбрасывает погоню. После трёх побед на охоту выходит вожак.','small');
 }
 info(area,'Исследовано '+s.explored.length+'/12 · поручений '+count+'/18');
 for(const n of realm.people.filter(n=>n.zone===s.region)){
  const mark=s.jobs[n.id]?' · '+(s.ties[n.id]<0?'недоверие':'союзник'):'';
  routeLink(area,portrait(n.id),n.name+' · '+n.role+mark,()=>navigateTo(n.x,n.y));
 }
 routeLink(area,null,realm.materials[idx]+' · сбор',()=>navigateTo(-6,1));
 routeLink(area,null,'Пристань · рыбалка',()=>navigateTo(0,8));
 if(localBoss){routeLink(area,tile(localBoss.id,true),'Логово · '+localBoss.name,()=>navigateTo(-5,-5));info(area,localBoss.story,'small')}
 for(const b of realm.bosses.filter(b=>b.zone===s.region&&b.id<=8)){
   routeLink(area,tile(b.id,true),b.name+(s[b.key]===0?' · побеждён':''),()=>navigateTo(...(b.id===8?[6,5]:b.id===0?[6,4]:[5,3])));
   info(area,b.story,'small');
 }
}
function settlement(){
 const panel=$('supply');
 panel.textContent='Припасы региона · '+supply+(supply>0?' · у костра можно получить траву раз в день':' · помоги жителям пополнить запас');
}
function drawRegion(){
 const box=$('interact');box.replaceChildren();
 const idx=zones.indexOf(s.region),mat=realm.materials[idx],amount=s.stock[s.region]||0;
 const camp=closeTo(0,0),near=locals.find(n=>closeTo(n.x,n.y));
 if(!s.hp||s.echo||s.embers.lane!==null)return;
 if(near&&!s.jobs[near.id]){
   regionButton(box,'Отдать материал · '+mat,{kind:'errand',npc:near.id,method:'make'}).disabled=!amount;
   regionButton(box,'Оплатить · '+(8+idx*2),{kind:'errand',npc:near.id,method:'donate'}).disabled=s.coins<8+idx*2;
   if(s.reputation>=10||s.skills.includes('lord'))regionButton(box,'Уговорить соседей',{kind:'errand',npc:near.id,method:'sway'});
   regionButton(box,'Присвоить припасы · −3 репутации',{kind:'errand',npc:near.id,method:'steal'});
   if(!amount)regionButton(box,'К залежам',()=>navigateTo(-6,1));
 }
 if(!practice&&closeTo(-6,1))timed(box,'Собрать · '+mat+' · 8 энергии',s.region,'prospect');
 if(!practice&&closeTo(0,8))timed(box,'Ловить рыбу · 6 энергии','fish','fish');
 if(camp&&(amount||s.wear||s.stock.fish)){
   const d=document.createElement('details');box.append(d);info(d,'Мастерская у костра','summary');
   info(d,mat+' ×'+amount+' · рыба ×'+(s.stock.fish||0));
   if(s.wear)regionButton(d,'Ремонт · '+(1+Math.floor(s.wear/3))+' монет',{kind:'repair'});
   if(s.stock.fish)regionButton(d,'Сварить зелье из рыбы',{kind:'cook'});
   if(amount){
     info(d,'Руна или окраска за 1 материал');
     for(const [id,title] of Object.entries(elements))if(id!==s.element)regionButton(d,title,{kind:'rune',element:id});
     for(const [color,title] of Object.entries({snow:'Снег',smoke:'Дым',honey:'Мёд'}))if(color!==s.dye)regionButton(d,title,{kind:'dye',color});
   }
 }
 if(camp&&s.dye!=='russet')regionButton(box,'Снять окраску',{kind:'dye',color:'russet'});
 const side=localBoss&&closeTo(-5,-5);
 const boss=side?localBoss:realm.bosses.slice(0,8).find(b=>b.zone===s.region&&s[b.key]&&closeTo(...(b.id?[5,3]:[6,4]))&&(b.id!==1||s.ash_mark));
 if(side){
  regionButton(box,'Атаковать · '+(s.lairs[boss.key]??boss.hp)+' HP',{kind:'challenge'},'primary');
  if(locals.some(n=>s.ties[n.id]>0))regionButton(box,'Заключить мир · 2 материала',{kind:'seal'}).disabled=amount<2;
 }
 if(boss){
  const turn=(s.turns[boss.key]||0)+1;
  const hp=side?s.lairs[boss.key]??boss.hp:s[boss.key];
  const row=document.createElement('div');row.className='location';row.append(tile(boss.id,true));
  info(row,boss.name+' · фаза '+(hp*2<=boss.hp?2:1)+' · слабость: '+elements[boss.weak]+(turn%3===0?' · '+boss.move+'!':''),'span');
  box.prepend(row);
 }
 if(boss||Array.from($('near').querySelectorAll('button')).some(b=>b.textContent.startsWith('Атаковать')&&!b.textContent.includes('общего'))){
  const bar=document.createElement('div');bar.className='combat';box.append(bar);
  if(!s.guard&&!s.dodge)regionButton(bar,'Уклонение · '+(s.skills.includes('shadow')?12:18),{kind:'dodge'});
  if(s.dodge)info(bar,'Следующий удар будет отражён','small');
  regionButton(bar,'Отступить',{kind:'retreat'});
  if(s.technique)info(bar,signs[s.technique],'small');
  else if(s.skills.length){
   const d=document.createElement('details');box.append(d);info(d,'Приёмы · 15 энергии','summary');
   for(const skill of s.skills)regionButton(d,signs[skill],{kind:'technique',skill}).disabled=s.energy<15;
  }
 }
 if(Object.keys(s.ailments).length)info(box,Object.keys(s.ailments).map(k=>statusNames[k]).join(' · '));
}
function timed(box,label,key,kind){
 const b=regionButton(box,label,{kind});b.dataset.until=s.timers[key]||0;b.dataset.label=label;
 refreshTimer(b);
}
function refreshTimer(b){
 const left=Math.ceil(+b.dataset.until-Date.now()/1000);
 b.disabled=left>0;
 b.textContent=b.dataset.label+(left>0?' · '+left+' с':'');
}
setInterval(()=>{if(!document.hidden&&!paused)document.querySelectorAll('[data-until]').forEach(refreshTimer)},1000);
function fillRecord(){
 if(!$('journal').hidden)storyJournal66(s);
 const book=$('moonBook');book.replaceChildren();
 info(book,'Пройдено '+Object.keys(s.moons||{}).length+' из 12. Отдохни у костра в любом регионе, чтобы войти в сон.');
 for(const [i,z] of zones.entries()){
   const row=info(book,'','div');row.className='moonEntry';
   const oath=s.moons?.[z];
   if(oath)row.append(tile(realm.bosses.find(b=>b.zone===z)?.id??i,true));
   const label=info(row,titles[i],'div');
   info(label,oath?(oath==='free'?'Дух на свободе · защита +2':'Искра · атака без защиты +2'):s.explored.includes(z)?'Сон ждёт у костра':'Не исследовано','small');
 }
 $('nature').textContent=natureText[s.nature]+' · доверие региона '+(s.renown[s.region]||0)+' · пощажено '+s.mercy_marks;
 const r=$('record');r.replaceChildren();
 if(s.pact)info(r,s.pact==='roots'?'Пакт корней · мирный путь в долине':'Пакт звона · +2 к каждому третьему удару');
 if(s.companion)info(r,'Дымок · поглощает до 4 урона на каждом третьем ответном ударе зверя.');
 const traits=Object.entries(s.styles).sort((a,b)=>b[1]-a[1]).filter(x=>x[1]>=1.6).slice(0,3).map(([k])=>habits[k]||k);
 info(r,'Репутация '+s.reputation+' · износ '+s.wear+'/30');
 if(traits.length)info(r,'Привычки · '+traits.join(', '));
 if(s.element)info(r,'Стихия · '+elements[s.element]);
 for(const [a,b,n] of [['claw','renew','Стальной коготь'],['shadow','tracker','Ночной дозор'],['mystic','alchemy','Эфирный целитель']]){
  if(s.skills.includes(a)&&s.skills.includes(b)){info(r,'Сочетание · '+n);break}
 }
 const stock=$('resources');stock.replaceChildren();
 for(const [z,count] of Object.entries(s.stock))if(count)info(stock,(z==='fish'?'Серебрянка':realm.materials[zones.indexOf(z)])+' ×'+count);
 for(const d of (s.deals||[]).slice().reverse())info(stock,d.side==='swap'?'Обмен · '+d.item+' → '+d.received:(d.side==='sell'?'Продано':'Куплено')+' · '+d.item+' · '+d.price);
 const log=$('decisions');log.replaceChildren();
 for(const ev of s.chronicle.slice().reverse())info(log,new Date(ev.time*1000).toLocaleDateString('ru')+' · '+ev.text);
 if(!log.children.length)info(log,'Здесь останется история твоих решений.');
}
function drawStandings(){
 const root=$('ranking');root.replaceChildren();
 for(const [i,p] of ladder.entries())info(root,(i+1)+'. '+p.name+' · '+p.rating);
 if(!ladder.length)info(root,'Первые места откроются после дуэлей.');
}

let exchangeKey='';
function exchangeUI(swap,players){
 const el=$('exchange');
 const items=s.loot.filter(x=>!x.crafted&&!Object.values(s.equipped_loot).includes(x.id));
 const key=JSON.stringify([swap,items,players.map(x=>[x.id,x.name]),s.region]);
 if(exchangeKey===key)return;
 exchangeKey=key;
 const old=el.querySelector('select')?.value;
 el.replaceChildren();
 const label=x=>x.name+' · '+x.rarity+' +'+x.bonus;
 if(swap){
  el.open=true;
  info(el,'Обмен с '+swap.names[1],'summary');
  for(const [i,x] of swap.items.entries())info(el,(i?'Получишь · ':'Отдашь · ')+(x?label(x):'Ожидается выбор')+(swap.yes[i]?' · подтверждено':''));
  if(swap.items.every(Boolean)&&!swap.yes[0])regionButton(el,'Подтвердить обмен',()=>submit({kind:'swap_confirm',rev:swap.rev}),'primary');
  regionButton(el,'Отменить обмен',()=>submit({kind:'swap_cancel',rev:swap.rev}));
 }else{
  info(el,'Прямой обмен','summary');
  if(!players.length){info(el,'Нужен второй игрок в этом регионе.');return}
 }
 if(!items.length){info(el,'Для обмена нужна вещь из добычи. Сними её с персонажа.');return}
 const select=document.createElement('select');select.setAttribute('aria-label','Предмет для обмена');
 for(const item of items)select.add(new Option(label(item),item.id));
 if(items.some(x=>x.id===old))select.value=old;
 el.append(select);
 if(swap)regionButton(el,'Изменить предложение',()=>submit({kind:'swap_edit',item:select.value,rev:swap.rev}));
 else for(const p of players)regionButton(el,'Предложить · '+p.name,()=>submit({kind:'swap_open',id:p.id,item:select.value}));
 info(el,'Меняйтесь по одной вещи. Любая замена снимает оба подтверждения. Без ответа обмен отменится через 2 минуты.','small');
 async function submit(a){
  if(busy)return;
  await act(a);
  await pollWorld();
 }
}

let convoy=null,convoyKey='';
function convoyPanel(){
 const panel=$('convoy'),box=$('cargo'),z=s.region;
 panel.hidden=practice||!convoy||convoy.zone!==z||!s.hp;
 if(panel.hidden)return;
 const {day,count}=convoy;
 const paid=s.convoy_paid===day,joined=s.convoy_day===day;
 const herb=s.inventory.includes('Лечебная трава'),fish=s.stock.fish||0,ore=s.stock[z]||0;
 const key=[z,day,count,joined,paid,herb,fish,ore,closeTo(0,0),s.convoy_zone].join('/');
 if(convoyKey===key)return;
 convoyKey=key;box.replaceChildren();
 $('convoyLabel').textContent='Караван · '+(paid?'награда получена':joined&&s.convoy_zone!==z?'в пути':count>=2?'путь открыт':count+' из 2 участников');
 info(box,'До 03:00 МСК · один груз в день. Вдвоём вы пополните запасы региона. За груз +6 опыта, за общий путь +12 монет и 1 эссенция.');
 if(paid)return;
 if(joined&&s.convoy_zone!==z){info(box,'Твой груз ждёт в регионе «'+titles[zones.indexOf(s.convoy_zone)]+'».');return}
 if(!closeTo(0,0)){regionButton(box,'К костру',()=>navigateTo(0,0));return}
 if(joined){
   if(count>=2)regionButton(box,'Забрать награду',{kind:'caravan_claim',day,zone:z});
   else info(box,'Груз принят. Ждём второго участника.');
   return;
 }
 for(const [item,label,have] of [['herb','Трава',herb],['fish','Рыба',fish],['ore',realm.materials[zones.indexOf(z)],ore]]){
   if(have)regionButton(box,'Отдать · '+label,{kind:'caravan_give',day,zone:z,item});
 }
 if(!herb&&!fish&&!ore)regionButton(box,'За рыбой к пристани',()=>navigateTo(0,8));
}
function trailActions(){
 if(!s.hp||s.region!=='cradle')return;
 const box=$('actions');
 if(s.wolf&&closeTo(-3,2)){
   if(s.inventory.includes('Лечебная трава'))regionButton(box,'Вылечить волка · 1 трава',{kind:'rescue'},'kindness');
   else{
     const herb=[[1,3],[-4,-2],[5,4]].find(([x,y])=>!s.herbs.some(p=>p[0]===x&&p[1]===y));
     if(herb)regionButton(box,'Найти траву для волка',()=>navigateTo(...herb));
   }
 }
 if(!s.companion||s.hunt!=='active')return;
 if(!s.trail&&s.boar&&closeTo(1,3))regionButton(box,'Дать Дымку взять след',{kind:'scent'},'kindness');
 if(s.trail==='scent'&&s.boar&&closeTo(5,-3))regionButton(box,'Отвлечь кабана и забрать сумку',{kind:'guide'},'kindness');
 if(s.trail==='found'&&closeTo(2,1))regionButton(box,'Вернуть сумку Лиске',{kind:'satchel'},'kindness');
}

// Song of the roots. Notes have names and persistent visual cues for muted play.
const chimes=[['Лист',392],['Вода',494],['Луна',587]];
function echoActions(){
 if(!s.hp||practice)return;
 if(s.region==='forest'&&s.sage==='active'&&s.boss===120&&!s.echo&&!s.pact&&!s.replay_at?.boss&&closeTo(6,4)){
   regionButton($('actions'),'Сыграть песню Стража',{kind:'echo_start'},'kindness');
 }
 if(s.region==='valley'&&s.pact==='roots'&&!s.valley_reward&&s.valley_beast===85&&closeTo(3,2)){
   regionButton($('actions'),'Показать Корень Ивы · пройти мирно',{kind:'valley_pass'},'kindness');
 }
}
let echoTimer,echoPlaying=false,echoStamp='';
function chime(n){
 const f=chimes[n][1];
 tone(f,f,.52,.13);tone(f*2,f*2.01,.22,.036);
}
function echoPanel(){
 const box=$('melody'),e=s.echo;
 box.hidden=!e;
 if(!e){clearTimeout(echoTimer);echoPlaying=false;echoStamp='';return}
 const stamp=e.id+'/'+e.revision;
 if(stamp===echoStamp)return;
 echoStamp=stamp;
 releaseKeys();target=null;
 const send=(kind,data={})=>{if(!busy&&!paused&&!echoPlaying)act({kind,id:e.id,revision:e.revision,...data})};
 box.replaceChildren();
 const done=e.step===e.song.length;
 info(box,done?'Страж склонил голову':'Песня Стража  ·  '+e.step+' / '+e.song.length,'strong');
 if(done){
   info(box,'«Когда-то ты пел мне перед сном. Что мне вернуть тебе теперь?» Выбери один амулет.');
   regionButton(box,'Корень Ивы · мирный путь в долине',()=>send('echo_pact',{oath:'roots'}));
   regionButton(box,'Колокольчик · +2 к каждому третьему удару',()=>send('echo_pact',{oath:'bell'}));
 }else{
   const hint=info(box,e.revision&&!e.step?'Мелодия сбилась. Попробуй с начала.':s.companion?'Первую ноту спел Дымок. Повтори оставшиеся четыре.':'Запомни порядок огней и повтори его.');
   hint.setAttribute('role','status');
   const row=info(box,'','div');row.className='notes';
   const keys=chimes.map(([name],n)=>regionButton(row,name,()=>{if(!echoPlaying&&!busy){chime(n);send('echo_play',{note:n})}}));
   const replay=regionButton(box,'Повторить мелодию',()=>play());
   function play(){
     if(echoPlaying)return;clearTimeout(echoTimer);
     let i=0;
     function tick(){
       for(const key of keys)key.classList.remove('lit');
       if(paused||i===e.song.length||echoStamp!==stamp){
         echoPlaying=false;
         for(const key of keys)key.disabled=false;
         replay.disabled=false;
         return;
       }
       echoPlaying=true;
       replay.disabled=true;
       for(const key of keys)key.disabled=true;
       const n=e.song[i++];keys[n].classList.add('lit');chime(n);
       echoTimer=setTimeout(tick,670);
     }
     tick();
   }
   if(!e.step){for(const key of keys)key.disabled=true;echoTimer=setTimeout(play,450);document.querySelector('aside').scrollTop=0}
 }
 regionButton(box,'Уйти от корней',()=>{clearTimeout(echoTimer);echoPlaying=false;send('echo_exit')});
}
function echoGlow(){
 if(s.region!=='forest'||!s.boss||s.sage!=='active'||s.boss!==120||s.pact||s.replay_at?.boss)return;
 const [x,y]=iso(6,4);
 g.save();g.translate(x,y);
 const r=35+(reduced?0:Math.sin(clock/370)*3);
 g.strokeStyle='#a1f7da';g.lineWidth=1.6;
 g.beginPath();g.ellipse(0,0,r,r*.44,0,0,Math.PI*2);g.stroke();
 if(!reduced&&quality!=='low')for(let i=0;i<9;i++){
   const a=clock*.001+i*2.4,h=(clock/20+i*19)%72;
   g.globalAlpha=1-h/72;ellipse(Math.cos(a)*r,-h,2,2,'#d7ffce');
 }
 g.restore();
}
