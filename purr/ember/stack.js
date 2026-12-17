// The twelve witnesses. Rows follow realm.zones.
const pagesOfAsh=[
 ['Имя в золе','В углях маленькая латунная бирка. Ты узнаёшь след собственных зубов. На обороте чужим почерком выведено «Если я опять вернусь, не называй меня».','Сберечь имя','Переплавить бирку'],
 ['Лес без эха','Послушники Тихого корня зашили в кору голоса умерших. Страж не даёт срубить ни ветки. Зимой в деревне замёрзнут трое.','Укрыть рощу','Отдать ветки семьям'],
 ['Чёрный переписчик','На камне ты находишь приказ стереть долину из летописей. Подпись принадлежит котёнку, который ещё не родился. Известь скроет и имена беглецов.','Снять оттиск','Спрятать беглецов'],
 ['Долг кровельщиков','Под каждой крышей бьётся колокол. Гильдия платит вдовам за один год чужой памяти. В счётной книге стоит цена твоего первого утра.','Вернуть книгу вдовам','Списать долги огнём'],
 ['Кузня солнца','Пепельный владыка сжёг своё войско, чтобы зажечь второе солнце. В темноте слышен хор. Пока он поёт, на склоне растёт хлеб.','Записать хор','Освободить певцов'],
 ['Тёплый лёд','Подо льдом город накануне катастрофы. Хранитель заморозил последнюю секунду. В окне кто-то снова и снова протягивает тебе лапу.','Оставить миг целым','Дать времени идти'],
 ['Лёгкие моря','Ныряльщики нашли клапан в груди затонувшего храма. Если открыть его, вернётся воздух. Последняя фреска растворится в соли.','Забрать фреску','Вернуть воздух'],
 ['Литейная душ','Подземные мастера не умели воскрешать. Они отливали память по старой форме. На рабочем столе двенадцать твоих масок и одна пустая.','Взять форму','Разбить литейную'],
 ['Суд изгнанных','За воротами живут те, кого не внесли в список следующего мира. Караул пропустит их, если ты отдашь свой пропуск. За ним охотятся обе стороны.','Предъявить список','Отдать пропуск'],
 ['Плата за утро','Безымянный страж показывает небо изнутри. Трещины затянуты нитями воспоминаний. За каждое бессмертие мир забывает один день.','Зашить трещину','Вернуть день'],
 ['Рука на верёвке','На барельефе Прародитель тянет за верёвку. Ты вспоминаешь тяжесть каната. Он пытался остановить тебя. В прошлой жизни звонарём был ты.','Принять вину','Перерезать канат'],
 ['Утро без тебя','Перед последним колоколом сидит котёнок. Он спрашивает, будет ли больно. Ты помнишь этот вопрос. В прошлый раз тебе никто не ответил.','Рассказать всё','Подарить тишину']
];
const finales=[
 ['Хранитель огня','Ты остаёшься у каната. Никто больше не платит за утро. Каждый рассвет ты забываешь одно лицо. Последним исчезает твоё.'],
 ['Последняя весна','Колокол падает в море. Мёртвые больше не возвращаются. Старые сады впервые за тысячу лет дают семена.'],
 ['Город многих жизней','Свидетели принимают по одной нити. Наутро все помнят чужое детство. Теперь у города нет единой правды.'],
 ['Тринадцатый голос','Дымок приносит бирку. На ней его имя. Впервые колокол зовёт не звонаря, а друга. Вы уходите до первого удара.']
];
let watchState=null,archivePage=0,batch='1',watch=false,nextBeat=0,autoTimer;
function loopArt(id,x,y,size){
 if(reduced||quality==='low')return false;
 const a=sheet(id);if(!a)return false;
 const i=Math.floor(clock/(id==='portal_loop'?105:85))%12;
 g.drawImage(a,i%4*320,Math.floor(i/4)*320,320,320,x-size/2,y-size*.95,size,size);return true;
}
function setupArchive(){
 const d=$('archive');
 $('bellOpen').onclick=()=>{
  if(!s?.archive||practice||busy||walk||paused||s.moon||s.echo||s.embers.lane!==null)return;
  releaseKeys();target=null;routeState();archivePage=s.bell.battle?3:0;d.showModal();archiveUI();
 };
 $('openGrowth').onclick=()=>{
  $('bellOpen').click();
  if(d.open&&!s.bell.battle){archivePage=5;archiveUI()}
 };
 $('bellClose').onclick=()=>d.close();
 d.onclose=()=>{watch=false;clearTimeout(autoTimer)};
 for(const [i,title] of ['История','Сила','Призыв','Башня','Дозор'].entries()){
  const b=regionButton($('chapters'),title,()=>{archivePage=i;archiveUI()});b.dataset.page=i;
 }
}
function bellError(text){
 watch=false;clearTimeout(autoTimer);
 if($('archive').open)$('bellReport').textContent=text||'Действие недоступно';
}
function sendBell(op,data={}){
 if(busy||paused||!$('archive').open)return;
 if(op==='turn'){
  if(performance.now()<nextBeat)return;
  nextBeat=performance.now()+s.archive.traits.delay+60;
 }
 act({kind:'bell',op,rev:s.bell.rev,...data});
}
function bellChange(a){
 if(a.kind!=='bell'||!$('archive').open)return;
 if(a.op==='watch'){watchState=null;Promise.resolve().then(()=>new Promise(resolve=>setTimeout(resolve,100))).then(()=>pollWorld()).then(()=>{if($('archive').open&&archivePage===4)archiveUI()})}
 if(a.op==='talent'||a.op==='skin')sample('rare_drop',.18);
 if(a.op==='story'||a.op==='end')sample('memory_fragment',.25);
 if(a.op==='draw'||a.op==='turn'&&!s.bell.battle)sample('rare_drop',.22);
 if(a.op==='turn'&&s.bell.battle)sample('attack');
 if(!s.bell.battle)watch=false;
 archiveUI(a.op==='turn');
}
function autoBeat(){
 clearTimeout(autoTimer);
 if(!watch||!$('archive').open||!s.bell.battle)return;
 autoTimer=setTimeout(()=>{
   if(!watch||!$('archive').open||!s.bell.battle)return;
   if(document.hidden||paused||busy||performance.now()<nextBeat){autoBeat();return}
   const f=s.bell.battle;
   sendBell('turn',{move:f.turn%3===2?'block':f.foes.length>1&&s.archive.traits.sweep?'sweep':'hit'});
 },Math.max(120,nextBeat-performance.now()+20));
}
function archiveUI(attack=false){
 const b=s.bell,t=s.archive.traits,z=s.region,i=zones.indexOf(z),root=$('pages');
 const line=(txt,tag='p')=>info(root,txt,tag);
 const btn=(title,op,data={},gold=false)=>regionButton(root,title,()=>sendBell(op,data),gold?'amber':'');
 if(b.battle)archivePage=3;
 for(const el of $('chapters').children){
  el.disabled=!!b.battle&&el.dataset.page!=='3';
  el.setAttribute('aria-pressed',String(+el.dataset.page===archivePage));
 }
 root.replaceChildren();root.scrollTop=0;
 $('dust').textContent=b.dust+' пыли';
 line(b.report,'div').id='bellReport';
 if(archivePage===5){growthUI(root);return}
 if(archivePage===0){
  const count=Object.keys(b.marks).length,row=pagesOfAsh[i],n=realm.people[s.archive.npc];
  line('Круг '+b.life+' · '+count+'/12 · '+titles[i],'small');
  line(row[0],'h2');
  const who=line('','div');who.className='seer';who.append(portrait(n.id));
  info(who,n.name+' · '+s.archive.voice,'span');
  if(b.ending){
   line(b.ending,'h2');line(finales.find(r=>r[0]===b.ending)[1]);
   line('Новый круг обновит 12 воспоминаний. Мир, отношения, вещи и сила останутся. Каждая разная концовка даёт +5 здоровья в башне.');
   btn('Начать новый круг','again');
  }else if(count===12){
   line('Кто встретит следующий рассвет?');
   for(let j=0;j<4;j++){
    if(j===2&&Object.values(b.marks).filter(x=>x===2).length<3)continue;
    if(j===3&&!(b.marks.cradle===0&&b.marks.ancient===2&&s.companion&&s.mercy_marks))continue;
    btn(['Остаться у каната','Сбросить колокол','Позвать свидетелей','Последовать за Дымком'][j],'end',{choice:j});
   }
  }else if(b.marks.cradle===undefined&&i)line('Начни в Зелёной колыбели.');
  else if(i===11&&count<11)line('Собери показания остальных одиннадцати свидетелей.');
  else{
   line(row[1]);
   if(b.marks[z]===undefined){
    line('Решение на весь круг · +12 пыли','small');
    btn(row[2]+' · +6 здоровья, доверие +1','story',{zone:z,choice:0});
    btn(row[3]+' · +1 атака, доверие −1','story',{zone:z,choice:1});
    if(s.archive.third)btn('Разделить память · доверие +2','story',{zone:z,choice:2},true);
    else line('Чтобы разделить память, заслужи доверие свидетеля или пройди сон региона.','small');
   }else line('Здесь ты уже сделал выбор. Дальше ищи свидетелей в других землях.');
  }
  for(const [key,val] of Object.entries(b.marks))line(titles[zones.indexOf(key)]+' · '+(val===2?'Общая память':pagesOfAsh[zones.indexOf(key)][val+2]),'small');
 }else if(archivePage===1){
  if(s.archive.growth)powerUI(root);
  else btn('Забрать '+Math.floor(b.bank/3600)+' пыли','claim',{},true).disabled=b.bank<3600;
  line('Характеристики снов · предел 100','h3');
  for(const k of ['1','10','100','max'])regionButton(root,k==='max'?'MAX':'×'+k,()=>{batch=k;archiveUI()},k===batch?'amber':'');
  const vals=[t.power,t.health,t.armor,t.delay+' мс',t.crit+'%',t.mult+'%',t.heal,'+'+t.find+'%'];
  Object.entries(b.stats).forEach(([stat,v],j)=>{
   const cost=n=>n*(2*v+n+7)/2;
   let n=batch==='max'?100-v:+batch;
   if(batch==='max')while(n&&cost(n)>b.dust)n--;
   const el=line('','div');el.className='point';
   info(el,['Удар','Жизнь','Защита','Интервал','Шанс крита','Крит','Лечение','Добыча'][j]+' · '+vals[j],'span');
   const buy=regionButton(el,!n||n+v>100?'—':'+'+n+' за '+cost(n),()=>sendBell('upgrade',{stat,count:batch}));
   buy.disabled=!n||v+n>100||cost(n)>b.dust;
  });
 }else if(archivePage===2){
  const lv=Math.min(5,Math.floor(b.draws/10));
  line('Кузня звона · ур. '+(lv+1),'h2');
  line('Призыв за 20 пыли. Каждые 10 призывов до уровня 6 растёт шанс редких вещей. Любой вид в выбранной категории равновероятен.');
  for(const [slot,label] of [['weapon','Оружие · 56'],['armor','Броня · 58'],['accessory','Реликвии · 187']])btn(label,'draw',{slot}).disabled=b.dust<20||s.loot.length>=100;
  line('Обычные '+(50-lv*2)+'% · необычные 30% · редкие '+(14+lv*2)+'% · эпические 4,8% · легендарные 1% · мифические 0,2%.','small');
  line('Вещи в рюкзаке. Повтор возвращает 4 пыли. Две вещи «Звон» дают +4 к атаке, три добавляют +5 брони в боях со стаей. Редкий предмет или гибрид открывают вихрь в башне.');
  line('Коллекция · '+b.album.length+'/301','h3');
  for(const name of b.album){const img=icon(name,42);if(img){img.title=name;img.alt=name;root.append(img)}}
 }else{
  if(archivePage===4){
   const w=watchState;
   line('Дозор · '+titles[i],'h2');
   if(!w||w.zone!==z){line('Обновляем сводку…');regionButton(root,'Сверить сводку',async()=>{await pollWorld();archiveUI()});return}
   line(w.rare?'Красная луна. К воротам вышли сразу три стаи.':'Дозор заметил стаю у ворот. Жители укрепляют заставу.');
   line('Общая защита · '+Math.min(3,w.score)+'/3 · припасы '+supply);
   line('Защита до '+new Date((w.period+1)*10800000).toLocaleTimeString('ru',{hour:'2-digit',minute:'2-digit'})+'. При успехе +'+(w.rare?3:1)+' припасов, при провале −1. Один вклад за смену на всех землях.');
   if(w.score>=3)line('Ворота устояли.');
   else if(b.watch===w.period)line('Твой вклад уже учтён.');
   else if(!closeTo(0,0))line('Помочь можно у костра.');
   else for(const [way,text,ok] of [['dust','Печать за 6 пыли · +2',b.dust>=6],['talk','Собрать соседей · доверие 2 · +1',s.renown[z]>=2],['stock','Укрепить за 1 местный материал · +3',s.stock[z]>0]])
    btn(text,'watch',{period:w.period,zone:z,way}).disabled=!ok;
   return;
  }
  const f=b.battle;
  if(!f){
   line('Ступени памяти','h2');
   line('Три волны отголосков. Автобой заканчивается после третьей волны. Поражение и отступление не ранят героя.');
   for(const [mode,label] of [['tower','Башня · этаж '+(b.floor+1)],['gold','Монетный двор · +8 монет'],['xp','Библиотека · +10 опыта'],['forge','Кузня · +14 пыли'],['evolve','Эволюция · '+b.forms+'/3']]){
    const runs=b.runs[mode];
    btn(label+(runs==null?'':' · '+(5-runs)+'/5'),'start',{mode},mode==='tower').disabled=runs>=5||mode==='evolve'&&(b.forms>=3||Object.keys(b.marks).length<2**b.forms);
   }
   line('По 5 побед в сутки в каждом ресурсном зале. Обновление в 03:00 МСК. Для роста нужны 1, 2 и 4 воспоминания. Каждая форма даёт +2 атаки в снах. Побед · '+b.wins,'small');
  }else{
   line('Волна '+f.wave+'/3 · '+(f.turn%3===2?'Сильный удар!':'Серия '+f.combo+'/3'),'h2');
   const arena=line('','div');arena.className='arena'+(attack&&!reduced?' lunge':'');
   for(const id of ['hero',...f.foes.map(()=>f.wave===3?'monsters':'actors')]){
    const el=info(arena,'','span'),num=id==='hero'?0:id==='actors'?8:(f.tier-1)%16;
    el.style.backgroundImage='url(ember/'+id+'.webp)';el.style.backgroundPosition=(num%4*100/3)+'% '+Math.floor(num/4)*100/3+'%';
   }
   if(attack){
    if(f.guarding)arena.classList.add('guarding');
    if(f.dealt)info(arena,(f.critical?'Крит ':'')+'−'+f.dealt,'b').className='enemyLoss';
    if(f.taken||f.guarding)info(arena,f.taken?'−'+f.taken:'Блок','b').className='heroLoss';
   }
   if(f.turn%3===2)arena.classList.add('danger');
   line('Ты · '+f.hp+'/'+t.health+'   ❖   Враги · '+f.foes.join(' + '));
   for(const [move,label] of [['hit','Удар'],['block','Блок'],['sweep','Вихрь']])if(move!=='sweep'||t.sweep)btn(label,'turn',{move},true).disabled=watch;
   regionButton(root,watch?'Остановить авто':'Автобой',()=>{watch=!watch;archiveUI()});
   btn('Отступить','leave');
   line('Блок отражает каждый третий удар. В другой ход блок стоит 3 здоровья.','small');
   autoBeat();
  }
 }
}
