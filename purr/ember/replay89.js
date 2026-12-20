let replay89Data=null,replay89Entries=[],replay89Frame=0,replay89Epoch=0,replay89Text='';
const replayMoves89={north:'Шаг вверх',south:'Шаг вниз',west:'Шаг влево',east:'Шаг вправо',
 strike:'Удар',brace:'Блок',pounce:'Рывок',backstep:'Отскок',rake:'Серия',parry:'Перехват',
 bash:'Толчок',riposte:'Ответный удар',decoy:'Ложный след',slip:'Скольжение',ambush:'Выход из эха',
 cover:'Прикрытие напарника',swap:'Смена фланга'};
const replayMaps89={circle:'Лунный круг',bridge:'Пепельный мост',yard:'Кузнечный двор',flanks:'Два фланга'};
function replayType89(e){return e.mode==='team'?'2×2':e.ranked?'Сезон 1×1':'Дружеская дуэль'}
async function openReplay89(id){
 if(practice)return;
 for(const other of ['arena73','team88'])if($(other).open)$(other).close();
 const dlg=$('replay89');
 if(!dlg.open)dlg.showModal();
 const epoch=++replay89Epoch;
 replay89Data=null;replay89Entries=[];replay89Text='Загрузка…';
 renderReplay89();
 try{
   const r=await request(id?'/arena-replay?id='+encodeURIComponent(id):'/arena-replays');
   if(epoch!==replay89Epoch)return;
   if(!r.ok){replay89Text='Повтор недоступен.';renderReplay89();return}
   const data=await r.json();
   if(epoch!==replay89Epoch)return;
   if(id){replay89Data=data;replay89Frame=data.key}
   else replay89Entries=data.entries||[];
   replay89Text='';renderReplay89();
 }catch(_){if(epoch===replay89Epoch){replay89Text='Нет связи. Попробуй снова.';renderReplay89()}}
}
function renderReplay89(){
 const root=$('replayBody89'),d=replay89Data;
 root.replaceChildren();
 const button=(host,label,fn,disabled=false)=>{
   const b=regionButton(host,label,fn,'huntGold');b.type='button';b.disabled=disabled;return b;
 };
 if(replay89Text){info(root,replay89Text,'p');button(root,'К списку',()=>openReplay89());return}
 if(!d){
   info(root,'Последние 12 записанных боёв за 30 дней. Повторы доступны только участникам и только после окончания.','p');
   if(!replay89Entries.length)info(root,'Записанных матчей пока нет. Старые бои не восстанавливаются задним числом.','p');
   for(const e of replay89Entries){
     const card=info(root,'','section');card.className='jobRow87';
     info(card,replayType89(e)+' · '+new Date(e.ended*1000).toLocaleDateString('ru-RU'),'strong');
     info(card,e.names.join(' · ')+' · ходов: '+e.rounds,'small');
     button(card,'Открыть повтор',()=>openReplay89(e.id));
   }
   return;
 }
 const current=d.tape[replay89Frame], solo=d.mode==='solo';
 info(root,replayType89(d)+' · '+(replayMaps89[d.stage]||'Арена'),'h3');
 const side=solo?d.you:Math.floor(d.you/2);
 info(root,(d.win===null?'Ничья':d.win===side?'Победа':'Поражение')+' · '+d.result,'p');
 const nav=info(root,'','div');nav.className='arenaActions73';
 const jump=n=>{replay89Frame=n;renderReplay89()};
 button(nav,'Назад на ход',()=>jump(replay89Frame-1),replay89Frame===0);
 button(nav,'Ключевой ход',()=>jump(d.key),replay89Frame===d.key);
 button(nav,'Вперёд на ход',()=>jump(replay89Frame+1),replay89Frame===d.tape.length-1);
 const label=info(root,'Выбрать ход ','label'),select=info(label,'','select');select.setAttribute('aria-label','Выбрать ход');
 for(const [i,f] of d.tape.entries()){const o=info(select,String(f.turn),'option');o.value=i}
 select.value=replay89Frame;
 select.onchange=()=>{jump(Number(select.value));$('replayBody89').querySelector('select')?.focus()};
 const summary=info(root,'Ход '+current.turn+'/'+d.tape.length+(replay89Frame===d.key?' · ключевой':'') ,'strong');
 summary.setAttribute('aria-live','polite');
 const grid=info(root,'','div');
 if(solo&&current.pos){
   grid.className='replayGrid89';
   grid.setAttribute('aria-label','Позиции после разрешения хода');
   for(let y=0;y<3;y++)for(let x=0;x<7;x++){
     const cell=info(grid,'','div');
     const seats=current.pos.flatMap((p,i)=>p[0]===x&&p[1]===y?[i]:[]);
     cell.dataset.wall=d.board?.[y]?.[x]==='#'?'yes':'no';
     if(seats.length){
       cell.classList.add('replayActor89');
       info(cell,seats.map(i=>'№'+(i+1)).join('/'),'b');
       cell.setAttribute('aria-label',seats.map(i=>d.names[i]).join(', '));
     }else info(cell,cell.dataset.wall==='yes'?'▩':'·','small');
   }
 }
 const rows=info(root,'','div');rows.className='teamBoard88';
 for(const [i,name] of d.names.entries()){
   const card=info(rows,'','section');card.className='teamSeat88';card.dataset.side=(solo?i:i>>1)===0?'a':'b';
   info(card,'№'+(i+1)+' · '+name+(i===d.you?' · ты':''),'strong');
   const m=current.actions[i],key=Array.isArray(m)?m[0]:m;
   const tgt=Array.isArray(m)&&key==='strike'?' → '+d.names[m[1]]:'';
   info(card,(replayMoves89[key]||'Пропуск')+tgt+(solo&&current.counters[i]?' · '+current.counters[i]:''),'small');
   info(card,'Здоровье: '+current.before[i]+' → '+current.hp[i]+(current.blocked?.[i]?' · защищено '+current.blocked[i]:''),'small');
   if(solo&&current.from_pos)info(card,'Клетка '+current.from_pos[i].map(n=>n+1).join(':')+' → '+current.pos[i].map(n=>n+1).join(':'),'small');
   if(!solo)info(card,'Фланг: '+(current.from_lane[i]?'правый':'левый')+' → '+(current.lane[i]?'правый':'левый'),'small');
 }
 button(root,'К списку повторов',()=>openReplay89());
}
