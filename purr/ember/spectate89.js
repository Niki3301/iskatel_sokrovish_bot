let watch89Code='',watch89Epoch=0,watch89Latest=null,watch89Note='',watch89Pending=new Set();
function openWatch89(){
 if(practice)return;
 watch89Epoch++;watch89Code='';watch89Latest=null;watch89Note='';
 if(!$('watch89').open)$('watch89').showModal();
 renderWatch89();
}
async function refreshWatch89(){
 const epoch=watch89Epoch, code=watch89Code;
 if(!code||watch89Pending.has(epoch)||!$('watch89').open||document.hidden)return;
 watch89Pending.add(epoch);
 try{
   const r=await request('/arena-watch',{headers:{'X-Purr-Watch':code}});
   if(epoch!==watch89Epoch||!$('watch89').open)return;
   if(!r.ok){
     watch89Latest=null;
     watch89Note=r.status===404?'Показ закрыт или код больше не действует.':'Не удалось подключиться к показу.';
     if(r.status===404||r.status===401){watch89Code='';watch89Epoch++}
   }else{
     const v=await r.json();
     if(epoch!==watch89Epoch||!$('watch89').open)return;
     if(!watch89Note&&JSON.stringify(v)===JSON.stringify(watch89Latest))return;
     watch89Latest=v;watch89Note='';
   }
   renderWatch89();
 }catch(_){
   if(epoch!==watch89Epoch||!$('watch89').open)return;
   watch89Latest=null;watch89Note='Нет связи. Пытаемся подключиться снова.';renderWatch89();
 }finally{watch89Pending.delete(epoch)}
}
setInterval(refreshWatch89,2200);
function renderWatch89(){
 const root=$('watchBody89'),v=watch89Latest;
 root.replaceChildren();
 if(!watch89Code){
   info(root,'Дружеская дуэль доступна по коду только с согласия обоих игроков. Показ идёт с задержкой не меньше 20 секунд.','p');
   const f=info(root,'','form');f.className='jobForm87';
   const label=info(f,'Код просмотра','label'),code=info(label,'','input');code.pattern='[a-fA-F0-9]{16}';
   code.minLength=16;code.maxLength=16;code.required=true;code.autocomplete='off';
   const b=info(f,'Смотреть бой','button');b.type='submit';
   f.onsubmit=e=>{
     e.preventDefault();if(!f.reportValidity())return;
     watch89Epoch++;watch89Code=code.value.toLowerCase();watch89Note='Подключаемся…';
     renderWatch89();refreshWatch89();
   };
 }else{
   info(root,'Чтение с задержкой не меньше '+(v?.delay??20)+' секунд. Действия в бою недоступны.','small');
   const b=regionButton(root,'Выйти из просмотра',()=>{
     watch89Epoch++;watch89Code='';watch89Latest=null;watch89Note='';renderWatch89();
   },'huntGold');b.type='button';
 }
 if(watch89Note)info(root,watch89Note,'p').setAttribute('role','status');
 if(!v)return;
 info(root,v.names.join(' · ')+' · '+(replayMaps89[v.stage]||'Дружеская арена'),'h3');
 if(v.ended)info(root,(v.win===null?'Ничья':'Победил '+v.names[v.win])+' · '+v.reason,'strong');
 const frame=v.tape.at(-1);
 if(!frame){info(root,v.ended?'Нет разыгранных ходов.':'Ждём первый разыгранный ход и задержку.','p');return}
 info(root,'Показан ход '+frame.turn,'strong').setAttribute('aria-live','polite');
 const grid=info(root,'','div');grid.className='replayGrid89';grid.setAttribute('aria-label','Поле на показанном ходу');
 for(let y=0;y<3;y++)for(let x=0;x<7;x++){
   const box=info(grid,'','div'),i=frame.pos.findIndex(p=>p[0]===x&&p[1]===y);
   box.dataset.wall=v.board?.[y]?.[x]==='#'?'yes':'no';
   if(i>=0){box.classList.add('replayActor89');box.setAttribute('aria-label',v.names[i]);info(box,'№'+(i+1),'b')}
   else info(box,box.dataset.wall==='yes'?'▩':'·','small');
 }
 for(const [i,name] of v.names.entries()){
   const row=info(root,'','section');row.className='jobRow87';
   info(row,'№'+(i+1)+' · '+name,'strong');
   info(row,(replayMoves89[frame.actions[i]]||'Пропуск')+' · здоровье '+frame.before[i]+' → '+frame.hp[i],'small');
 }
}
