let arena73=null,arenaEpoch73=0,arenaBusy73=false,arenaMap73='circle',arenaStamp73='',arenaOffset73=0;
function openArena73(){
 if(!s||practice){$('msg').textContent='Для живой дуэли нужен игровой сервер.';return}
 releaseKeys();target=null;routeState();
 if(!$('arena73').open)$('arena73').showModal();
 arenaStamp73='';$('arenaNotice73').textContent='';
 renderArena73();pollWorld();
}
function syncArena73(data){
 arena73=data;arenaOffset73=Date.now()/1000-data.now;
 const invite=data.match?.phase==='invite'&&data.match.seat===1;
 $('arenaOpen73').textContent=invite?'Живая дуэль · приглашение':'Живая дуэль';
 renderArena73();
}
async function submitArena73(kind,extras={}){
 if(arenaBusy73)return;
 const m=arena73?.match;
 const a={kind,...(m?{match:m.id,rev:m.rev}:{}),...extras};
 const status=$('arenaNotice73');
 arenaBusy73=true;arenaEpoch73++;status.textContent='';renderArena73();
 try{
   const r=await request('/act',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(a)});
   const v=await r.json();
   if(r.ok)syncArena73(v.arena);
   else status.textContent=v.error||'Действие не принято.';
 }catch(_){status.textContent='Нет связи. Матч сохранён на сервере. Обнови после подключения.'}
 finally{arenaBusy73=false;arenaEpoch73++;renderArena73();pollWorld()}
}
const arenaNames73={west:'Шаг влево',east:'Шаг вправо',north:'Шаг вверх',south:'Шаг вниз',strike:'Удар',brace:'Блок',
 pounce:'Рывок',backstep:'Отскок',rake:'Серия',parry:'Перехват',bash:'Толчок',riposte:'Возврат',
 decoy:'Ложный след',slip:'Скольжение',ambush:'Выход из эха'};
function arenaTime73(){
 let timer=$('arenaTime73');
 const until=arena73?.match?.until??arena73?.ranking?.ticket?.expires;
 if(timer&&until){
   const left=Math.max(0,Math.ceil(until-Date.now()/1000+arenaOffset73));
   timer.textContent=left?' · '+left+' с':' · Время вышло';
 }
}
setInterval(arenaTime73,400);
function renderArena73(){
 const dlg=$('arena73');
 if(!dlg?.open)return;
 const m=arena73?.match,root=$('arenaBody73'),r=arena73?.ranking;
 const sig=JSON.stringify([m,m?null:arena73?.peers,r,arenaBusy73,arenaMap73]);
 if(sig===arenaStamp73)return;
 arenaStamp73=sig;
 const scroll=dlg.scrollTop;
 const openDetails=new Set([...root.querySelectorAll('details[open]')].map(e=>e.dataset.arenaDetail));
 const focus=root.contains(document.activeElement)?document.activeElement?.dataset.arenaKey:null;
 root.replaceChildren();
 function button(host,label,kind,extras={},disabled=false,key=kind){
   const el=info(host,label,'button');el.type='button';el.disabled=disabled||arenaBusy73;
   el.dataset.arenaKey=key;el.onclick=()=>submitArena73(kind,extras);
   return el;
 }
 function timer(host,label){
   const row=info(host,label,'strong');
   const clock=info(row,'','span');clock.id='arenaTime73';arenaTime73();
 }
 if(!arena73){info(root,'Подключаемся к арене…','p');return}
 if(!m){
   info(root,'У обоих игроков '+arena73.hp+' здоровья. Экипировка преимущества не даёт.','p');
   const ranked=info(root,'','section');ranked.className='arenaRank75';
   info(ranked,'Рейтинговые дуэли · '+(r.season?.label||'тест'),'h3');
   if(r.season){
     const day=n=>new Intl.DateTimeFormat('ru-RU',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'}).format(new Date(n*1000));
     info(ranked,day(r.season.start)+' → '+day(r.season.end)+' · смена в 00:00 UTC','small');
   }
   info(ranked,r.score===null?'Калибровка: '+r.calibration+'/'+r.placements:'Рейтинг: '+r.score,'strong');
   if(r.mark)info(ranked,r.mark+' · знак профиля, без бонусов','small').className='arenaMark78';
   const rankRow=info(ranked,'','div');rankRow.className='arenaActions73';
   if(r.ticket){
     timer(ranked,'Ищем живого соперника');
     button(rankRow,'Выйти из очереди','arena_unqueue');
   }else{
     button(rankRow,'Встать в очередь','arena_queue');
     info(ranked,'Без ботов. Калибровка после пяти зачётных матчей.','p');
   }
   const history=info(ranked,'','details');
   history.dataset.arenaDetail='current';
   history.open=openDetails.has('current');
   info(history,'Матчи сезона и таблица лидеров','summary');
   const seasonGames=r.seasonHistory||r.history;
   if(!seasonGames.length)info(history,'Рейтинговых матчей в этом сезоне пока нет.','p');
   else for(const game of seasonGames)arenaGame75(history,game);
   info(history,'Лидеры после калибровки','h3');
   if(!r.board.length)info(history,'Никто ещё не завершил калибровку.','small');
   for(const [i,p] of r.board.entries())info(history,(i+1)+'. '+p.name+' · '+p.score+(p.mark?' · '+p.mark:''),'p');
   if(r.olderHistory?.length||r.badges?.length){
     const archive=info(ranked,'','details');
     archive.dataset.arenaDetail='archive';
     archive.open=openDetails.has('archive');
     info(archive,'Архив и сезонные знаки','summary');
     const seasonName=id=>id!==null&&Number(id)>=0?'Сезон '+(Number(id)+1):'Тестовый зачёт';
     for(const badge of r.badges||[])info(archive,seasonName(badge.season)+' · '+badge.mark+' · без бонусов','small');
     for(const game of r.olderHistory||[]){
       info(archive,seasonName(game.season),'small');
       arenaGame75(archive,game);
     }
   }
   if(r.ticket)return;
   info(root,'Дружеские вызовы · без рейтинга','h3');
   const maps=info(root,'','div');maps.className='arenaActions73';
   for(const [id,[name]] of Object.entries(arena73.boards)){
     const b=info(maps,name,'button');b.type='button';b.dataset.arenaKey='map-'+id;
     b.setAttribute('aria-pressed',String(id===arenaMap73));b.onclick=()=>{arenaMap73=id;renderArena73()};
   }
   info(root,arena73.boards[arenaMap73][1],'p');
   const peers=info(root,'','div');peers.className='arenaActions73 arenaPeers73';
   for(const p of arena73.peers)button(peers,'Вызвать: '+p.name,'arena_invite',{id:p.id,board:arenaMap73},false,'invite-'+p.id);
   if(!arena73.peers.length)info(root,'Сейчас нет других игроков в сети. Открой игру с другом и зайдите в «Игроки».','p');
 }else{
   const own=m.seat,other=1-own,board=arena73.boards[m.map];
   info(root,(m.ranked?'Рейтинговая · ':'')+board[0]+' · '+m.names[other],'h3');
   if(m.watch){
     const viewing=info(root,'','details');
     viewing.dataset.arenaDetail='watch';
     viewing.open=openDetails.has('watch');
     info(viewing,'Зрители по коду','summary');
     info(viewing,'Только с согласия обоих. Код покажет разыгранные ходы этого боя с задержкой не меньше '+m.watch.delay+' секунд.','small');
     if(m.watch.code){
       const code=info(viewing,m.watch.code,'code');code.className='watchCode89';
       const copy=info(viewing,'Скопировать код просмотра','button');copy.type='button';
       copy.onclick=async()=>{try{await navigator.clipboard.writeText(m.watch.code);$('arenaNotice73').textContent='Код скопирован.'}
         catch(_){$('arenaNotice73').textContent='Код: '+m.watch.code}};
     }else if(m.watch.mine)info(viewing,'Ждём согласия второго игрока.','small');
     if(m.watch.mine||m.phase!=='ended')
       button(viewing,m.watch.mine?'Отозвать просмотр':'Разрешить зрителей','arena_watch',{allow:!m.watch.mine});
   }
   if(m.ranked&&m.season!==null&&m.season!==undefined){
     const n=Number(m.season);
     info(root,(n>=0?'Сезон '+(n+1):'Тестовый сезон')+' · зачёт закреплён за стартом матча','small');
   }
   if(m.phase==='invite'){
     timer(root,own===0?'Ждём ответ':'Тебя вызывают на дуэль');
     info(root,board[1],'p');
     const row=info(root,'','div');row.className='arenaActions73';
     if(own===1)button(row,'Принять вызов','arena_accept');
     button(row,own===0?'Отозвать вызов':'Отклонить','arena_leave');
   }else if(m.phase==='choose'){
     timer(root,m.my_style?'Стиль выбран. Ждём соперника.':'Выбери стиль');
     if(m.opponent_ready)info(root,'Соперник уже выбрал стиль.','small');
     if(m.my_style)info(root,arena73.styles[m.my_style].name,'p');
     const row=info(root,'','div');row.className='arenaActions73';
     for(const [style,d] of Object.entries(arena73.styles)){
       const box=info(row,'','section');figure72(box,style);
       button(box,d.name,'arena_style',{style},Boolean(m.my_style),'style-'+style);
       info(box,d.hint,'small');
     }
     button(root,'Отменить матч','arena_leave');
   }else if(m.phase==='battle'){
     timer(root,'Ход '+(m.turn+1)+'/'+arena73.limit+(m.my_pick?' · Твой ход принят':m.opponent_ready?' · Соперник готов':' · Выбери ход'));
     const bars=info(root,'','div');bars.className='arenaBars73';
     for(const i of [own,other]){
       const box=info(bars,'','div');
       const name=(i===own?'Ты':'Соперник')+' · '+arena73.styles[m.styles[i]].name;
       info(box,name+' · '+m.hp[i]+'/'+arena73.hp,'small');
       const bar=info(box,'','progress');bar.value=m.hp[i];bar.max=arena73.hp;bar.setAttribute('aria-label',name);
     }
     const field=info(root,'','div');field.className='arenaBoard73';field.setAttribute('aria-label',board[0]);field.setAttribute('role','group');
     board[2].forEach((line,y)=>Array.from(line).forEach((tile,x)=>{
       const i=m.pos.findIndex(p=>p[0]===x&&p[1]===y);
       const cell=info(field,'','div');cell.dataset.tile=tile==='#'?'wall':i<0?'empty':i===own?'you':'rival';
       const label=tile==='#'?'Преграда':i<0?'Свободно':i===own?'Ты':'Соперник';
       cell.setAttribute('aria-label',label+' · '+(x+1)+', '+(y+1));
       cell.title=label;
       if(i>=0){figure72(cell,m.styles[i]);info(cell,i===own?'Ты':'Цель','small')}
       else info(cell,tile==='#'?'▨':'·','span').setAttribute('aria-hidden','true');
     }));
     info(root,m.charge?'Ресурс стиля готов.':board[1],'small');
     if(m.last)arenaLast73(root,m);
     if(m.my_pick)info(root,'Выбран: '+arenaNames73[m.my_pick]+'. Ходы раскрываются одновременно.','p');
     else{
       const row=info(root,'','div');row.className='arenaActions73';
       for(const move of m.moves){
         const b=button(row,move.label,'arena_turn',{move:move.key},!move.allowed,'move-'+move.key);
         b.title=move.note;b.setAttribute('aria-description',move.note);
       }
     }
     button(root,'Сдаться','arena_leave');
   }else{
     const title=m.winner===null?'Без победителя':m.winner===own?'Победа':'Поражение';
     info(root,title+' · '+m.reason,'strong');
     if(m.last)arenaLast73(root,m);
     if(m.ranked){const game=r.history.find(x=>x.id===m.id);if(game)arenaGame75(root,game);}
     if(m.replay)regionButton(root,'Открыть повтор',()=>openReplay89(m.replay),'huntGold');
     const row=info(root,'','div');row.className='arenaActions73';
     if(m.turn>0&&!m.ranked)button(row,m.my_again?'Ждём реванш':m.opponent_again?'Принять реванш':'Реванш','arena_rematch',{},m.my_again);
     button(row,'Выйти из матча','arena_dismiss');
   }
 }
 dlg.scrollTop=scroll;
 if(focus)Array.from(root.querySelectorAll('button')).find(b=>!b.disabled&&b.dataset.arenaKey===focus)?.focus({preventScroll:true});
}
function arenaLast73(root,m){
 const o=m.seat,j=1-o,f=m.last;
 info(root,'Ты: '+arenaNames73[f.actions[o]]+' ('+f.damage[o]+' урона'+(f.counters[o]?', '+f.counters[o]:'')+
   ') · Соперник: '+arenaNames73[f.actions[j]]+' ('+f.damage[j]+' урона'+(f.counters[j]?', '+f.counters[j]:'')+')','small');
}

function arenaGame75(host,game){
 const row=info(host,'','div');row.className='arenaResult75';
 const outcome=game.outcome==='win'?'Победа':game.outcome==='loss'?'Поражение':'Ничья';
 const delta=(game.delta>=0?'+':'')+game.delta;
 info(row,outcome+' · '+game.opponent+(game.counted?' · '+delta:' · без зачёта'),'strong');
 info(row,(arena73.boards[game.map]?.[0]||game.map)+' · '+game.reason+(game.note?' · '+game.note:''),'small');
 info(row,game.advice,'p');
}
