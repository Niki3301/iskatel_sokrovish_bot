let team88=null,teamBusy88=false,teamEpoch88=0,teamStamp88='',teamOffset88=0,teamExit88=false;
function syncTeam88(v){
 if(v){team88=v;teamOffset88=v.now-Date.now()/1000}
 const b=$('teamOpen88');
 if(!b)return;
 b.hidden=practice;
 b.textContent=team88?.match?'2×2 · продолжить матч':team88?.ticket?'2×2 · поиск':'Командная арена 2×2';
 renderTeam88();
}
function openTeam88(){
 if(practice)return;
 cancelStep();releaseKeys();
 if(!$('team88').open)$('team88').showModal();
 teamStamp88='';teamExit88=false;$('teamNotice88').textContent='';
 renderTeam88();pollWorld();
}
function timerTeam88(){
 const el=$('teamTimer88');
 if(!el)return;
 const until=team88?.match?.until??team88?.ticket;
 el.textContent=until?Math.max(0,Math.ceil(until-Date.now()/1000-teamOffset88))+' с':'';
}
setInterval(timerTeam88,400);
async function submitTeam88(op,extra={}){
 if(teamBusy88||busy)return;
 teamBusy88=true;teamEpoch88++;renderTeam88();
 try{
   const m=team88?.match;
   if(await act({kind:'team88_'+op,...(m?{match:m.id,rev:m.rev}:{}),...extra})){
     $('teamNotice88').textContent='';teamExit88=false;
   }else $('teamNotice88').textContent=$('msg').textContent||'Действие не принято.';
 }finally{teamBusy88=false;teamEpoch88++;renderTeam88();pollWorld()}
}
function renderTeam88(){
 const d=$('team88'),root=$('teamBody88'),v=team88,m=v?.match;
 if(!d?.open)return;
 if(!v){root.textContent='Подключаемся к арене…';return}
 const sig=JSON.stringify([m,v.ticket,v.blocked,teamBusy88,teamExit88]);
 if(sig===teamStamp88)return;
 teamStamp88=sig;
 const scroll=d.scrollTop, focus=root.contains(document.activeElement)?document.activeElement?.dataset.teamKey:'';
 root.replaceChildren();
 const button=(host,label,key,fn,disabled=false)=>{
   const b=regionButton(host,label,fn,'huntGold');
   b.dataset.teamKey=key;b.disabled=disabled||teamBusy88;return b;
 };
 const exec=(host,label,op,data={},key=op)=>button(host,label,key,()=>submitTeam88(op,data));
 const timer=host=>info(host,'','strong').id='teamTimer88';
 if(!m){
   info(root,'Четыре живых игрока. Режим без рейтинга, ботов и бонусов экипировки.','p');
   if(v.blocked)info(root,'Сначала выйди из дуэли 1×1 или её очереди.','p');
   else if(v.ticket){
     info(root,'Ищем четырёх игроков. Очередь переживает обновление страницы.','p');
     timer(root);
     exec(root,'Выйти из очереди 2×2','unqueue');
   }else exec(root,'Встать в очередь 2×2','queue');
 }else{
   const own=m.you, me=m.members[own],side=Math.floor(own/2);
   const ally=m.members[own^1];
   const meta=info(root,m.phase==='choose'?'Выбор роли':m.phase==='battle'?'Раунд '+(m.turn+1)+'/'+v.limit:'Матч окончен','h3');
   if(m.phase!=='ended')timer(meta);
   const board=info(root,'','div');board.className='teamBoard88';
   for(const [i,p] of m.members.entries()){
     const row=info(board,'','section');row.className='teamSeat88';row.dataset.side=i<2?'a':'b';
     info(row,(i<2?'А':'Б')+' · '+p.name+(i===own?' · ты':''),'strong');
     info(row,(p.lane===0?'Левый':'Правый')+' фланг · '+p.hp+'/'+v.max_hp,'small');
     const bar=info(row,'','progress');bar.max=v.max_hp;bar.value=p.hp;bar.setAttribute('aria-label','Здоровье: '+p.name);
     info(row,(p.role?v.roles[p.role]+' · ':'')+(p.out?'Выбыл':p.ready?'Ход принят':p.online?'Ждём ход':'Нет связи'),'small');
   }
   if(m.last)info(root,'Раунд '+m.last.turn+' · тебе урона: '+m.last.hits[own]+', прикрыто: '+m.last.blocked[own],'p');
   if(m.phase==='ended'){
     info(root,m.win===null?'Ничья':m.win===side?'Победа команды':'Команда проиграла','h3');
     info(root,m.reason+' · рейтинг не менялся.','p');
     if(m.replay)button(root,'Открыть повтор','replay',()=>openReplay89(m.replay));
     exec(root,'Закрыть командный матч','dismiss');
   }else if(m.phase==='choose'&&!me.role){
     info(root,'Нападающий сильнее на своём фланге. Страж лучше прикрывает напарника.','p');
     for(const [role,label] of Object.entries(v.roles))exec(root,label,'role',{role},role);
   }else if(m.phase==='battle'&&!me.out&&!m.mine){
     const choices=info(root,'','div');choices.className='arenaActions73';
     for(const [i,p] of m.members.entries())
       if(Math.floor(i/2)!==side&&!p.out)exec(choices,'Удар: '+p.name,'turn',{move:'strike',target:i},'strike-'+i);
     exec(choices,'Блок','turn',{move:'brace'},'brace');
     if(!ally.out){
       exec(choices,'Прикрыть напарника','turn',{move:'cover'},'cover');
       exec(choices,'Сменить фланг','turn',{move:'swap'},'swap');
     }
     info(root,'Ходы скрыты. Смена фланга и прикрытие срабатывают до одновременных ударов.','small');
   }else if(m.left)exec(root,'Покинуть комнату','dismiss');
   else info(root,me.out?'Ты выбыл. Можно досмотреть или закрыть окно.':m.mine?'Твой ход принят. Остальные видят только отметку готовности.':'Роль выбрана. Ждём остальных.','p');
   if(m.phase!=='ended'&&!me.out){
     if(!teamExit88)button(root,'Покинуть бой 2×2','leave',()=>{teamExit88=true;renderTeam88()});
     else{
       info(root,'Ты выбываешь, команда продолжает без тебя.','small');
       exec(root,'Подтвердить выход из 2×2','leave');
       button(root,'Остаться','stay',()=>{teamExit88=false;renderTeam88()});
     }
   }
 }
 d.scrollTop=scroll;timerTeam88();
 if(focus)Array.from(root.querySelectorAll('button')).find(b=>!b.disabled&&b.dataset.teamKey===focus)?.focus({preventScroll:true});
}
