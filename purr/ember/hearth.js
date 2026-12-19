let fieldPage='Охота',fieldTarget=null;
const riftSkills={
 claw:['Багряный коготь','+4 урона за попадание'],
 shell:['Каменная шерсть','−3 входящего урона, минимум 2'],
 charge:['Третий звон','Каждый третий ход против цели наносит ещё 12 урона'],
 spark:['Око совы','+12% к шансу критического удара, максимум 65%'],
 bloom:['Цветок жизни','Сразу восстановить 30 здоровья'],
 well:['Роса','+5 здоровья после каждой волны']
};
function travelTabs(v){
 const nav=$('fieldNav');nav.replaceChildren();
 for(const title of ['Охота','Тайна','Дом','Пушок','Гильдии',...(v.witness?['Сюжет']:[])]){
   const b=regionButton(nav,title,()=>{fieldPage=title;drawHuntBook();$('huntBook').scrollTop=0});
   b.setAttribute('aria-pressed',String(fieldPage===title));
 }
}
function fieldMenu(page){
 if(!s?.camp||practice)return;
 releaseKeys();target=null;routeState();fieldPage=page;drawHuntBook();
 if(!$('huntBook').open)$('huntBook').showModal();
 $('huntBook').scrollTop=0;
}
function trailTo(x,y){
 $('huntBook').close();fieldTarget={x,y,zone:s.region,page:fieldPage};navigateTo(x,y);
}
function arrived(){
 if(!fieldTarget||!s||busy||walk||target||document.hidden||paused)return;
 const f=fieldTarget;fieldTarget=null;
 if(s.region===f.zone&&s.hp&&closeTo(f.x,f.y)&&!document.querySelector('dialog[open]'))fieldMenu(f.page);
}
setInterval(arrived,250);
function riftChoice(box,h){
 const r=h.run;
 info(box,'Волна '+r.wave+' пройдена · '+r.total+' пыли','strong');
 if(r.drop)info(box,r.drop,'small');
 info(box,'Выбери дар до конца этого забега.','p');
 for(const key of r.options){
   const b=regionButton(box,'',async()=>{
     if(await act({kind:'hunt_pick',serial:h.serial,wave:r.wave,key}))$('huntBook').close();
   },'gift '+key);
   info(b,riftSkills[key][0],'strong');info(b,riftSkills[key][1],'small');
 }
 regionButton(box,'Завершить и уйти',async()=>{if(await act({kind:'hunt_stop',serial:h.serial}))$('huntBook').close()});
}
function paintVillage(root,v){
 if(fieldPage==='Гильдии'){guildBoard(root);return}
 if(fieldPage==='Сюжет'){witnessPage(root,v);return}
 const c=v.camp,d=v.village,z=v.region,L=d.levels,atHome=closeTo(0,0);
 const box=info(root,'','section');box.className='homestead';
 const title=(m)=>info(box,m,'strong'),p=m=>info(box,m,'p'),tip=m=>info(box,m,'small');
 function doIt(label,op,extra={},locked=false,node=box){
   regionButton(node,label,async()=>{
     const pos=$('huntBook').scrollTop;
     if(await act({kind:'village',op,zone:z,rev:d.rev,...extra})){
       petJoy=performance.now()+1200;sample('loot');drawHuntBook();$('huntBook').scrollTop=pos;
     }else tip('Действие недоступно. Проверь ресурсы и положение на карте.');
   },'huntGold').disabled=locked;
 }
 if(v.hunts.run||v.first_night==='danger'||v.bell.battle||v.echo||!v.hp||v.moon||v.embers.lane!==null){
   p('Сначала вернись к мирному исследованию карты.');return;
 }
 if(fieldPage==='Отголоски'&&v.frontier){
   memoryMenu(box,v);
   if(v.frontier.lines.length===4)tip('Ты вспомнил эту жизнь. Камни следующей земли расскажут другую историю.');
   return;
 }
 if(fieldPage==='Письмо'&&c.mail){
   const m=c.mail;
   box.classList.add('moonPost');
   miniature(box,fluff);
   tip('Лунная почта · '+m.finished+'/12');
   title(c.tale[0]);
   p(c.tale[2+d.choices[z]]);p(m.line);
   if(m.stage==='trail'){
     if(closeTo(...m.spot))doIt('Прочитать письмо','read');
     else regionButton(box,'К бирюзовому огоньку',()=>trailTo(...m.spot),'huntGold');
   }else if(m.stage==='carry'){
     if(!atHome)regionButton(box,'Доставить к костру',()=>trailTo(0,0),'huntGold');
     else{
       tip('Выбери получателя. За доставку +20 опыта. Изменить решение нельзя.');
       doIt('Жителям · +2 доверия','deliver',{dest:'home'});
       tip('+3 припаса, +1 репутация'+(m.garden<3?' и ещё 1 припас за каждый сбор сада.' :'.'));
       doIt('Пушку · +5 дружбы','deliver',{dest:'bee'},!!d.trip);
       tip(d.trip?'Дождись возвращения Пушка.':m.shield<3?'При смертельном ударе стаи Пушок спасёт тебя с '+(m.shield+1)*10+' HP. Раз в 3 минуты вне забегов.':'Защита уже на максимуме.');
     }
   }else{
     tip('Доставлено · '+(m.stage==='home'?c.host:'Пушок'));
     regionButton(box,'К следующей тайне',()=>fieldMenu('Тайна'));
   }
   info(root,'Доставленные письма','h3');
   for(const [name,line] of c.delivered){
     const row=info(root,'','section');info(row,name,'strong');info(row,line,'p');
   }
   if(!m.finished)info(root,'Здесь останутся ответы на твои письма.','p');
   return;
 }
 if(fieldPage==='Тайна'){
   box.append(portrait(realm.people.find(n=>n.zone===z).id));
   if(v.witness?.open)regionButton(box,v.witness.title,()=>fieldMenu('Сюжет'),'huntGold');
   title(c.tale[0]);tip(c.host+' · доверие '+c.trust+' · находки '+Object.keys(d.choices).length+'/12');
   const choice=d.choices[z];
   const trophy=c.recipes?.find(r=>r.key==='field');
   if(trophy?.state==='missing')tip('Первая разгаданная тайна даст трофей «'+trophy.trophy+'».');
   else if(trophy?.state==='held')tip(trophy.trophy+' уже в сумке трофеев. Рецепт есть в «Дом → Кузница».');
   if(choice===undefined){
     p(c.tale[1]);
     if(!closeTo(...c.spot)){
       regionButton(box,'По следу · '+(Math.abs(v.x-c.spot[0])+Math.abs(v.y-c.spot[1]))+' кл.',()=>trailTo(...c.spot),'huntGold');
       tip('Ищи золотой огонёк на карте.');
     }else{
       doIt('Отдать жителям','discover',{choice:0});tip('+2 доверия, 3 припаса и 1 материал');
       doIt('Забрать себе','discover',{choice:1});tip('−1 доверие, 6 припасов и 3 материала');
     }
   }else{
     p(c.tale[2+choice]);tip('Пушок теперь доступен в магазине спутников.');
     if(c.mail)regionButton(box,'Лунная почта',()=>fieldMenu('Письмо'),'huntGold');
     regionButton(box,'К поселению',()=>fieldMenu('Дом'));
   }
   if(choice!==undefined){
     const area=info(root,'','section');area.className='mineRoom';cavern(area,v);
     if(v.depth&&v.depth.level<3)root.prepend(area);
   }
   if(v.frontier){
     const relic=info(root,'','section');relic.className='homestead moonPost';memoryMenu(relic,v);
   }
   drawOrders(root,v);
   info(root,'Память земель','h3');
   for(const [name,text] of c.memories){const row=info(root,'','section');info(row,name,'strong');info(row,text,'p')}
   if(!c.memories.length)info(root,'В каждом регионе тебя ждёт одна история. Выбор сохраняется.','p');
   return;
 }
 if(fieldPage==='Пушок'){
   miniature(box,fluff);
   title(['Малыш','Искатель','Золотой страж'][c.form-1]+' · Пушок');
   tip('Дружба '+d.bond+' · рыба '+(v.stock.fish||0));
   const bar=info(box,'','progress');bar.max=c.form===1?10:30;bar.value=d.bond;
   p(c.form===3?'Высшая форма.':('Следующая форма при '+bar.max+' очках. Находки, волны, кормление и вылазки укрепляют дружбу.'));
   if(c.mail?.shield){
     const left=Math.max(0,d.rescueAt-c.now);
     tip('Защита · '+c.mail.shield*10+' HP · '+(d.trip?'Пушок в пути':left?'через '+left+' с':'готова'));
     tip('Пушок спасает от смертельного удара стаи раз в 3 минуты вне забегов. Облик спутника можно менять.');
   }else if(c.mail)tip('Доставь Пушку письмо через «Тайну», чтобы открыть защиту.');
   if(!c.bonded){tip('Раскрой тайну региона или развей две тени.');return}
   const habit=c.companion?.habit;
   tip(habit==='scout'?'Любит играть: приносит больше из экспедиций.':habit==='home'?'Любит ласку: общение восстанавливает до 4 здоровья.':'Игры и ласка формируют привычку Пушка.');
   if(!d.trip)regionButton(box,lightChoice('pet')===fluff?'Оставить дома':'Взять с собой',()=>{$('huntBook').close();wearLight(fluff)},'huntGold');
   if(!atHome){regionButton(box,'К костру',()=>trailTo(0,0));return}
   if(d.trip){
     const due=d.trip.end-c.now;
     const b=regionButton(box,'',()=>doCollect(),'huntGold');
     const start=performance.now();
     function refresh(){
       if(!b.isConnected)return;
       const left=Math.ceil(due-(performance.now()-start)/1000);
       b.disabled=left>0;b.textContent=left>0?'До возвращения · '+left+' с':'Встретить Пушка';
       if(left>0)setTimeout(refresh,1000);
     }
     async function doCollect(){
       if(await act({kind:'village',op:'collect',zone:z,rev:d.rev})){sample('loot');drawHuntBook()}
     }
     refresh();
   }else{
     doIt('Угостить рыбой · +4','feed',{},!v.stock.fish);
     const wait=Math.max(0,Math.ceil((c.companion?.ready||0)-now58()));
     doIt('Погладить · +2 дружбы','pet',{},wait>0);
     doIt('Поиграть с огоньком · 3 энергии','play',{},wait>0||v.energy<3);
     if(wait){
       const ready=info(box,'','small'),start=performance.now();
       function careClock(){
         if(!ready.isConnected)return;
         const left=Math.max(0,Math.ceil(wait-(performance.now()-start)/1000));
         if(!left){drawHuntBook();return;}
         ready.textContent='Пушок отдохнёт через '+Math.floor(left/60)+':'+String(left%60).padStart(2,'0');
         setTimeout(careClock,1000);
       }
       careClock();
     }
     if(L.nest)doIt('В экспедицию · 5 мин','send');
     else tip('Построй питомник в разделе «Дом», чтобы отправлять Пушка на поиски.');
   }
   tip(d.report);return;
 }
 title('Убежище у огня');tip('Припасы '+d.supplies+' · эссенция '+v.essence);
 p(c.material+' ×'+(v.stock[z]||0));tip(d.report);
 if(!atHome){regionButton(box,'Вернуться к костру',()=>trailTo(0,0),'huntGold');return}
 if(c.mail?.garden)tip('Лунная почта · +'+c.mail.garden+' к урожаю каждые 15 минут');
 if(c.harvest)doIt('Собрать урожай · +'+c.harvest,'harvest');
 if(L.lab)doIt('Сварить зелья ×'+L.lab+' · 1 материал','brew',{},!v.stock[z]);
 if(L.house&&d.choices[z]!==undefined&&!d.friends.includes(z)){
   tip(c.host+' · нужно доверие от 1 и место в доме');
   doIt('Пригласить в сад','invite',{},d.friends.length>=L.house||c.trust<1);
 }
 tip('Жители · '+(c.guests.join(', ')||'пока никого')+' · '+d.friends.length+'/'+(L.house||0));
 info(root,'Строительство','h3');
 info(root,'Запасы дают тайны земель, охота, сад и экспедиции.','small');
 for(const [key,[name,text]] of Object.entries(c.plans)){
   const row=info(root,'','section'),lvl=L[key]||0,cost=3*(lvl+1);
   info(row,name+' · '+lvl+'/3','strong');info(row,text,'p');
   if(lvl<3)doIt((lvl?'Улучшить':'Построить')+' · '+cost+' прип.', 'build',{building:key},d.supplies<cost,row);
   if(key==='forge'&&c.recipes){
     info(row,c.forge_set,'h3');
     info(row,'2 предмета: +4 к атаке · 3 предмета: ещё +5 к защите. Трофеи не занимают место в сумке.','small');
     for(const recipe of c.recipes){
       const entry=info(row,'','div');
       const stat=recipe.slot==='armor'?'к защите':recipe.slot==='weapon'?'к атаке':'к урону';
       info(entry,recipe.name+' · +'+recipe.bonus+' '+stat,'strong');
       info(entry,recipe.trophy+' · '+(recipe.state==='used'?'рецепт выполнен':recipe.state==='held'?'в наличии':recipe.source),'p');
       if(recipe.state!=='used')doIt('Создать: '+recipe.name,'craft_trophy',{recipe:recipe.key},
         !lvl||recipe.state!=='held'||v.loot.length>=100,entry);
     }
     if(v.loot.length>=100)info(row,'Освободи место в сумке. Трофеи не пропадут.','small');
     if(!lvl)info(row,'Построй кузницу, чтобы использовать трофеи.','small');
   }
   if(key==='forge'&&lvl){
     for(const i of v.loot){
       const n=(i.temper||0)+1;
       if(n<=lvl)doIt(i.name+' +'+n+' · 2 прип. и '+n+' эсс.','temper',{item:i.id},v.essence<n||d.supplies<2,row);
     }
   }
 }
}
function drawDiscovery(){
 if(!s.camp||s.hunts.run)return;
 const mail=s.village.choices[s.region]!==undefined;
 if(mail&&s.camp.mail?.stage!=='trail')return;
 const [x,y]=iso(...(mail?s.camp.mail.spot:s.camp.spot));
 g.save();g.translate(x,y);
 const offset=reduced?0:Math.sin(clock*.004)*3;
 ellipse(0,0,14,5,'#ffb42566');
 g.translate(0,-17+offset);g.fillStyle=mail?'#6cffe1':'#ffdc70';g.strokeStyle='#6b3627';g.lineWidth=1.5;
 g.beginPath();g.moveTo(0,-11);g.lineTo(6,0);g.lineTo(0,9);g.lineTo(-6,0);g.closePath();g.fill();g.stroke();
 ellipse(-1,-3,1.8,3,'#fffce7');g.restore();
}
let bannerState;
function updateBanners(next){
 if(!next||JSON.stringify(next)===JSON.stringify(bannerState))return;
 bannerState=next;
 if(fieldPage==='Гильдии'&&$('huntBook').open){
   const scroll=$('huntBook').scrollTop;
   drawHuntBook();$('huntBook').scrollTop=scroll;
 }
}
function guildBoard(root){
 const board=info(root,'','section');board.className='homestead';
 info(board,'Гильдии · общий сундук','strong');
 info(board,'Выбери знамя до понедельника, 03:00 МСК. Охота на зверя, пощада и волна разлома дают по 1 очку, стройка 3, находка 5, экспедиция 2, урожай 1.','p');
 const b=bannerState;
 if(!b){info(board,'Загружаем таблицу…','small');regionButton(board,'Обновить',pollWorld);return}
 async function send(op,team){
   if(await act({kind:'banner',op,team,period:b.period})){
     sample('loot');await pollWorld();drawHuntBook();
   }
 }
 for(const [i,t] of b.teams.entries()){
   const row=info(root,'','section');
   info(row,t.name+(b.team===i?' · твоя гильдия':''),'strong');
   info(row,'Участников '+t.members+' · очков '+t.score,'p');
   const bar=info(row,'','progress');bar.max=30;bar.value=t.score;
   if(b.team===null)regionButton(row,'Вступить на неделю',()=>send('join',i),'huntGold');
   if(b.team===i){
     info(row,'Нужно 30 общих очков. Твой вклад '+b.score+' из 5.','small');
     if(!b.claimed)regionButton(row,'6 припасов и 30 пыли',()=>send('claim',i),'huntGold').disabled=t.score<30||b.score<5;
     else info(row,'Сундук получен','small');
   }
 }
}
function drawOrders(root,v){
 const orders=v.orders||[],d=v.village;
 info(root,'Заказы · '+(d.orders||[]).length+'/100','h3');
 info(root,'За заказ получишь 12 монет, 8 опыта и +1 доверия.','small');
 for(const o of orders){
   const el=info(root,'','section');
   info(el,o.name+' · '+o.task,'strong');
   const [label,count]={fish:['Рыба',v.stock.fish],supplies:['Припасы',d.supplies],dust:['Пыль',v.bell.dust],stock:[v.camp.material,v.stock[v.region]],essence:['Эссенция',v.essence]}[o.kind];
   info(el,label+' · '+(count||0)+' / '+o.qty,'p');
   if(closeTo(o.x,o.y))regionButton(el,'Передать ×'+o.qty,{kind:'order',id:o.id},'huntGold').disabled=!(count>=o.qty);
   else regionButton(el,'К жителю',()=>trailTo(o.x,o.y));
 }
 if(!orders.length)info(root,'Все заказы этого региона выполнены.','p');
}
function drawRanks(root,v){
 const block=info(root,'','details'),stat=v.hunts.stats;
 const earned=([key,,,n])=>(stat[key]||0)>=n;
 const ready=v.ranks.filter(earned).length;
 info(block,'Ремесло и странствия · доступно '+ready,'summary');
 block.open=ready>0;
 const grid=info(block,'','div');grid.className='medals';
 for(const row of v.ranks){
   const [key,name,rank,n]=row,card=info(grid,'','section');
   info(card,name+' · '+(rank+1),'strong');
   info(card,(stat[key]||0)+' / '+n,'small');
   if(earned(row)){card.style.order=-1;regionButton(card,'+4 пыли',{kind:'deed',key,rank},'huntGold')}
 }
}
let digBusy=false;
function cavern(root,v){
 const scene=v.depth;
 if(!scene){regionButton(root,'К спуску в шахту',()=>trailTo(...v.camp.spot),'huntGold');return}
 if(scene.level===3){info(root,'Все три этажа исследованы.','small');return}
 const [x,y]=scene.pos,r=scene.radius;
 const palettes=[['#0c182b','#475164','#4a586d','#1f2c40'],['#0b2436','#2b6070','#387083','#193345'],['#201c3b','#56517a','#60587e','#34294a']];
 const [walls,cold,warm,edge]=palettes[scene.level];
 const goal=scene.goal, drained=scene.level===1&&goal&&goal.done===goal.total;
 info(root,scene.title+' · '+(scene.level+1)+'/3','strong');
 if(scene.hint)info(root,scene.hint,'small');
 if(goal){
   info(root,goal.text+' · '+goal.done+'/'+goal.total,'strong');
   const dist=(n,pos,up,down)=>n===pos?'':(n>pos?up:down)+Math.abs(n-pos);
   const guides=goal.targets.map(([u,w,name])=>name+': '+[dist(u,x,'→','←'),dist(w,y,'↓','↑')].filter(Boolean).join(' '));
   if(guides.length)info(root,guides.join('  ·  '),'small');
   else info(root,'Путь к стражу открыт.','small');
 }
 const symbols={chest:['#ffd569','◆'],trap:['#fe8c76','!'],spring:['#69eacc','≈'],echo:['#e0acff','✦'],event:['#f6ddbc','?'],
   winch:['#ffdb85','⚙'],sluice:['#82efff','⚑'],rune:['#f8baff','◇'],rapid:[drained?'#488a92':'#8fdfff','≈']};
 info(root,'До лестницы → '+(15-x)+'   ↓ '+(15-y)+' · здоровье '+v.hp+' · энергия '+v.energy,'small');
 const map=info(root,'','canvas');map.width=600;map.height=410;map.className='caveView';
 const ctx=map.getContext('2d');
 function drawMap(){
  const k=260/(2*r+1),t=k*.56;
  for(const [u,w,kind] of scene.tiles){
   const a=300+(u-x-w+y)*k,b=224+(u-x+w-y)*t;
   const wall=kind==='wall';
   ctx.fillStyle=wall?walls:(u+w)%2?cold:warm;
   ctx.strokeStyle=edge;ctx.lineWidth=2;
   ctx.beginPath();ctx.moveTo(a-k,b);ctx.lineTo(a,b-t);ctx.lineTo(a+k,b);ctx.lineTo(a,b+t);ctx.closePath();ctx.fill();ctx.stroke();
   if(wall){
     ctx.globalAlpha=.55;sprite(ctx,'scenery',6,a,b+t*.5,k*1.15);ctx.globalAlpha=1;
   }else if(u===x&&w===y){
     ellipseOn(ctx,a,b,k*.69,t*.7,'#ffec99');sprite(ctx,'hero',0,a,b,k*1.8);
   }else if(kind==='rock')sprite(ctx,'scenery',6,a,b,k*1.22);
   else if(kind==='exit')sprite(ctx,'scenery',7,a,b,k*1.65);
   else if(kind!=='floor'){
     const [color,glyph]=symbols[kind];
     ctx.fillStyle=color;ctx.textAlign='center';ctx.font='bold 25px Georgia';ctx.fillText(glyph,a,b+8);
   }
  }
  if(scene.guardian){
   if(scene.guardian.instinct?.turns)ellipseOn(ctx,300,224,45,24,scene.guardian.instinct.aura+'99');
   ellipseOn(ctx,365,206,35,18,scene.guardian.warning?'#e57a52aa':'#7f633e88');
   if(!sprite(ctx,'monsters',[6,7,9][scene.level],365,206,102)){
    ctx.fillStyle='#ffce61';ctx.textAlign='center';ctx.font='28px Georgia';ctx.fillText('◆',365,187);
   }
  }
 }
 drawMap();
 for(const name of scene.guardian?['scenery','monsters']:['scenery']){
   const atlas=art.get(name);
   if(atlas&&!atlas.complete)atlas.addEventListener('load',()=>{if(map.isConnected)drawMap()},{once:true});
 }
 info(root,scene.report,'small').setAttribute('role','status');
 if(scene.guardian){
   const boss=scene.guardian,box=info(root,'','section');box.className='homestead';
   info(box,boss.name+' · '+boss.hp+'/'+boss.max+' здоровья','h3');
   const health=info(box,'','progress');health.max=boss.max;health.value=boss.hp;
   health.setAttribute('aria-label','Здоровье стража');
   const hint={current:'Течение пошло к лестнице. Уворот затрачивает ход, но даёт сильный ответ.',mirror:'Зеркальный щит ослабит прямой удар. Блок вернёт стражу больше урона.',lunge:'Змей бросается вперёд. Блок отразит выпад.'};
   info(box,hint[boss.move]||(boss.warning?'Страж замахнулся. Блок отразит удар и даст контратаку.':'Страж открыт. Удар стоит 4 энергии, блок восстанавливает до 6.'),'p');
   const moves=info(box,'','div');moves.className='caveNav';
   const instinct=boss.instinct;
   if(instinct)info(box,instinct.turns?instinct.name+' · ещё ходов: '+instinct.turns:instinct.name+' · заряд '+instinct.charge+'%', 'small');
   const choices=[['strike','Удар'],['guard',boss.warning?'Блок и контратака':'Блок'],['retreat','Отступить']];
   if(boss.move==='current')choices.splice(2,0,['dodge','Уворот и удар']);
   if(instinct?.charge===100&&!instinct.turns)choices.push(['instinct','Пробудить инстинкт']);
   for(const [op,label] of choices){
     const btn=regionButton(moves,label,async()=>{
       if(digBusy||busy)return;
       digBusy=true;
       try{
         const top=$('huntBook').scrollTop;
         if(await act({kind:'depth_guardian',zone:v.region,revision:scene.revision,op})){
           sample(op==='strike'?'attack':'click');
           if($('huntBook').open){drawHuntBook();$('huntBook').scrollTop=top;}
         }
       }finally{digBusy=false;}
     },op==='strike'?'huntGold':'');
     btn.disabled=op==='strike'&&v.energy<4;
   }
   return;
 }
 if(scene.event){
   const e=scene.event;
   info(root,e.place,'strong');info(root,e.text,'p');info(root,e.price+' · '+e.gift,'small');
   for(const accept of [true,false])regionButton(root,accept?'Согласиться':'Пройти мимо',async()=>{
     const top=$('huntBook').scrollTop;
     if(await act({kind:'depth_event',zone:v.region,revision:scene.revision,accept})){
       drawHuntBook();$('huntBook').scrollTop=top;
     }else if(!root.querySelector('.lack'))info(root,'Не хватает ресурсов. Вернись позже или пройди мимо.','p').className='lack';
   });
   return;
 }
 const nav=info(root,'','div');nav.className='caveNav';
 for(const [i,[dx,dy,label]] of [[1,0,'Восток'],[0,1,'Юг'],[-1,0,'Запад'],[0,-1,'Север']].entries()){
   const cell=scene.tiles.find(([u,w])=>u===x+dx&&w===y+dy);
   const prefix={rock:'Разбить',winch:'Поднять ворот',sluice:'Открыть шлюз',rune:'Вернуть имя',rapid:drained?'':'Вброд'};
   const b=regionButton(nav,(prefix[cell[2]]?prefix[cell[2]]+' · ':'')+label,async()=>{
     if(digBusy||busy)return;
     digBusy=true;
     try{
       const top=0;
       if(await act({kind:'depth',zone:v.region,revision:scene.revision,direction:i})){
         if(cell[2]==='chest')sample('loot');
         else tone(185,110,.07,.035);
         drawHuntBook();$('huntBook').scrollTop=top;
       }
     }finally{digBusy=false}
   });
   b.disabled=cell[2]==='wall'||cell[2]==='rock'&&v.energy<3||cell[2]==='winch'&&v.energy<4;
 }
 info(root,'? встреча · ◆ тайник · ! обвал · ≈ источник · ✦ эхо. Завал стоит 3 энергии. Перед каждой лестницей ждёт страж.','p');
}

function witnessPage(root,v){
 const w=v.witness;if(!w)return;
 const box=info(root,'','section');box.className='homestead witnessChapter';
 if(w.open){
   const face=portrait(0);face.dataset.witnessFace=String(w.step===4?1:w.step===0?0:-1);
   face.setAttribute('role','img');face.setAttribute('aria-label','Портрет Лиски');box.append(face);
 }
 info(box,w.title,'h3');
 const progress=info(box,w.step===4?'Глава завершена':'Глава 1 · '+w.step+'/4','small');
 progress.setAttribute('aria-live','polite');
 const bar=info(box,'','progress');bar.max=4;bar.value=w.step;bar.setAttribute('aria-label','Прогресс главы');
 if(!w.open){
   info(box,'Раскрой тайну Зелёной колыбели или найди один камень памяти, чтобы поговорить с Лиской.','p');
   if(w.zone)regionButton(box,'К тайне региона',()=>fieldMenu('Тайна'));
   return;
 }
 for(const line of w.lines)info(box,line,'p');
 if(w.step===4){witnessSequel66(root,w);return;}
 if(!w.zone){info(box,'Продолжение главы ждёт в Зелёной колыбели.','small');return}
 if(!w.calm){info(box,'Заверши текущий бой или испытание, чтобы продолжить.','small');return}
 const label=['Поговорить с Лиской','Осмотреть корни','Поднять бубенчик','Вернуться к костру'][w.step];
 const message=info(box,'','small');message.setAttribute('role','status');
 async function reply(choice){
   message.textContent='';
   if(await act({kind:'witness',op:w.op,rev:w.rev,choice})){sample('loot');drawHuntBook()}
   else message.textContent='Не удалось продолжить. Проверь, что ты у нужного места, и попробуй ещё раз.';
 }
 if(!closeTo(...w.point)){regionButton(box,'К месту · '+label,()=>trailTo(...w.point),'huntGold');return}
 if(w.op==='finish'){
   info(box,'Выбор останется в журнале. Любой вариант принесёт 24 опыта.','small');
   regionButton(box,'Повесить у костра · +2 доверия Лиски',()=>reply('share'),'huntGold');
   regionButton(box,'Оставить себе · +1 эссенция',()=>reply('keep'),'huntGold');
 }else regionButton(box,label,()=>reply(),'huntGold');
}

function witnessSequel66(root,w){
 const q=w.sequel;if(!q)return;
 const box=info(root,'','section');box.className='homestead witnessChapter';
 info(box,q.title,'h3');
 info(box,q.step===3?'Глава 2 завершена':'Глава 2 · '+q.step+'/3','small');
 info(box,q.step===3?q.lines.at(-1):q.intro,'p');
 if(q.step===3)return;
 if(q.step===2)info(box,q.lines[0],'p');
 if(!w.zone){info(box,'Продолжение ждёт в Зелёной колыбели.','small');return}
 if(!w.calm){info(box,'Заверши текущий бой или испытание.','small');return}
 const note=info(box,'','small');note.setAttribute('role','status');
 async function send(op){
   if(await act({kind:'witness',op,rev:q.rev})){
     if(op==='second_scout'||op==='second_cache')petJoy=performance.now()+1200;
     sample('memory_fragment');drawHuntBook();
   }else note.textContent='Не удалось продолжить. Проверь, что ты у нужного места.';
 }
 if(q.scout)regionButton(box,closeTo(0,0)?'Попросить Пушка разведать тропу · 3 энергии':'К Пушку у костра',
   ()=>closeTo(0,0)?send('second_scout'):trailTo(0,0));
 if(q.cache){
   info(box,q.guidance,'small');
   regionButton(box,closeTo(...q.cache)?'Открыть тайник Пушка':'К тайнику Пушка',
      ()=>closeTo(...q.cache)?send('second_cache'):trailTo(...q.cache));
 }
 regionButton(box,closeTo(...q.point)?q.label:'К месту · '+q.label,
   ()=>closeTo(...q.point)?send(q.op):trailTo(...q.point),'huntGold');
}
function storyJournal66(v){
 const box=$('storyJournal66'),w=v.witness;
 if(!box)return;
 box.hidden=!w;box.replaceChildren();if(!w)return;
 box.className='homestead';
 const q=w.sequel;
 info(box,q?.title||w.title,'strong');
 const summary=!w.open?'Найди камень памяти, раскрой тайну Колыбели или поговори с Лиской после поражения.':
    q?.step===3?q.lines.at(-1):
    !w.zone?'Вернись в Зелёную колыбель.':
    q?.step===1?'Следующий шаг: '+q.label.toLowerCase()+' · '+q.place+(q.cache?' (Пушок отметил тайник).':'.'):
    q?'Следующий шаг: '+q.label.toLowerCase()+'.':
    ['Лиска ждёт у костра.','Осмотри корни яблони.','Найди бубенчик под камнем.','Вернись к костру и реши, кому доверить бубенчик.'][w.step];
 info(box,summary,'small');
 if(q?.step!==3)regionButton(box,'Открыть главу',()=>fieldMenu('Сюжет'));
}
function witnessPins66(){
 const w=s.witness,q=w?.sequel;
 if(!q||!w.zone||!w.calm||!zoomed||q.step===0)return;
 const positions=q.step===3?[[q.world,q.branch==='share'?'Фонарь Лиски':'Личная метка',q.branch==='share'?'#ffcd76':'#acdcff']]:
   (q.step===1?[[q.point,q.place,'#ffde8a'],...(q.cache?[[q.cache,'Тайник Пушка','#a3e6af']]:[])]:[]);
 for(const [[x,y],label,color] of positions){
   const [u,v]=iso(x,y),wide=c.width/(2*camera.k),tall=c.height/(2*camera.k);
   if(Math.abs(u-camera.x)>wide+20||Math.abs(v-camera.y)>tall+25)continue;
   if(q.step===3){
     if(q.branch==='share'){
       const glow=haloSheet('witness66-lantern',[[0,'#ffecabb8'],[.46,'#ffbf6040'],[1,'#ffbf6000']]);
       const r=quality==='low'?20:27;
       g.drawImage(glow,u-r,v-19-r,2*r,2*r);
       g.fillStyle='#644633';g.fillRect(u-2,v-20,4,22);
       g.fillStyle='#ffdc8c';g.fillRect(u-5,v-23,10,9);
       g.fillStyle='#4b392f';g.fillRect(u-7,v-26,14,3);
     }else{
       ellipseOn(g,u,v-4,9,5,'#546a87');
       ellipseOn(g,u,v-7,5,3,'#9cc7de');
     }
   }else ellipseOn(g,u,v,13,6,color+'70');
   g.save();g.fillStyle=color;g.strokeStyle='#20272d';g.lineWidth=1.5;
   g.beginPath();g.moveTo(u,v-19);g.lineTo(u+7,v-11);g.lineTo(u,v-3);g.lineTo(u-7,v-11);g.closePath();g.fill();g.stroke();
   if(closeTo(x,y)){
     g.font='bold 11px system-ui';g.textAlign='center';g.strokeText(label,u,v-23);g.fillText(label,u,v-23);
   }
   g.restore();
 }
}
