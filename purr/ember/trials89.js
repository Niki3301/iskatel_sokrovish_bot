let trials89=null,trialsBusy89=false,trialsText89='',trialsLoad89=0;
let studio89={map:'ring',rival:'mentor',style:'guard',limit:'15',code:''};
async function openTrials89(){
 if(practice)return;
 cancelStep();releaseKeys();
 if(!$('trials89').open)$('trials89').showModal();
 const load=++trialsLoad89;
 trialsText89='Загружаем испытания…';trials89=null;renderTrials89();
 try{
   const r=await request('/arena-trials');
   if(load!==trialsLoad89)return;
   if(!r.ok){trialsText89='Испытания сейчас недоступны.';return}
   trials89=await r.json();trialsText89='';
 }catch(_){if(load===trialsLoad89)trialsText89='Нет связи. Открой испытания повторно.'}
 finally{if(load===trialsLoad89)renderTrials89()}
}
async function trialAct89(op,data={}){
 if(trialsBusy89||busy)return;
 trialsBusy89=true;trialsText89='';renderTrials89();
 const r=trials89?.run;
 try{
   if(await act({kind:'trial89_'+op,...(r?{run:r.id,rev:r.rev}:{}),...data})){
     trials89=s.trials89;
     if(op==='publish')trialsText89='Код готов. Его можно скопировать ниже.';
     if(op==='turn')dojoSound72(data.action);
   }else trialsText89=$('msg').textContent||'Действие не принято.';
 }finally{trialsBusy89=false;renderTrials89()}
}
function renderTrials89(){
 const d=$('trials89'),root=$('trialsBody89'),v=trials89;
 if(!d?.open)return;
 const scroll=d.scrollTop, focus=root.contains(document.activeElement)?document.activeElement?.dataset.trialKey:'';
 root.replaceChildren();
 $('trialsNotice89').textContent=trialsText89;
 function button(host,label,key,fn,disabled=false){
   const b=regionButton(host,label,fn,'huntGold');b.type='button';
   b.dataset.trialKey=key;b.disabled=disabled||trialsBusy89;return b;
 }
 if(!v)return;
 const r=v.run;
 const describe=cfg=>v.maps[cfg.map]+' · '+v.rivals[cfg.rival]+' · '+v.styles[cfg.style].name+' · до '+cfg.limit+' ходов';
 if(r){
   info(root,r.kind==='weekly'?'Недельное испытание':'Испытание по коду','h3');
   info(root,describe(r.settings),'p');
   if(r.result){
     info(root,r.result==='win'?'Победа за '+r.rev+' ходов':'Попытка окончена','strong');
     info(root,r.result==='win'?'Осталось здоровья: '+r.hp+' из '+r.max_hp+'.':'Снаряжение и прогресс героя не менялись.','p');
     if(r.result==='win'&&r.kind==='weekly'&&r.week===v.week.id&&v.personal)
       info(root,'Лучшее за неделю: '+v.personal.turns+' ходов, '+v.personal.hp+' здоровья.','p');
     button(root,'Назад к испытаниям','leave',()=>trialAct89('leave'));
   }else{
     info(root,'Ты: '+r.hp+'/'+r.max_hp+' · '+v.rivals[r.settings.rival]+': '+r.enemy_hp+'/'+r.max_enemy_hp,'strong');
     info(root,'Ход '+(r.rev+1)+'/'+r.max_turns+' · '+r.charge_name+': '+(r.charge?'готов':'нет'),'small');
     info(root,r.forecast.label,'strong');info(root,r.forecast.hint,'small');
     const board=info(root,'','div');board.className='dojoBoard71';board.dataset.pattern=r.forecast.kind;
     for(let i=0;i<r.cells;i++){
       const p=i===r.player,enemy=i===r.rival,warning=r.forecast.tiles.includes(i);
       const cell=info(board,'','div');
       const wall=i<r.bounds[0]||i>r.bounds[1];
       cell.className='dojoCell71'+(warning?' danger71':'')+(p?' active71':'')+(enemy?' rival71':'');
       if(wall)cell.dataset.wall='yes';
       cell.setAttribute('aria-label',(i+1)+(wall?' · закрыто':p?' · ты':enemy?' · соперник':warning?' · опасно':''));
       if(warning||enemy&&r.forecast.kind==='open')dojoCue72(cell,r.forecast.kind);
       if(p||enemy)figure72(cell,p?r.style:'rival');
       else info(cell,wall?'▩':warning?'!':'·','b');
       info(cell,p?'Ты':enemy?'Цель':String(i+1),'small');
     }
     const moves=info(root,'','div');moves.className='dojoMoves71';
     for(const m of r.moves){
       const b=button(moves,m.label,m.key,()=>trialAct89('turn',{action:m.key}),!m.allowed);
       b.title=m.note;
     }
     if(r.history.length)info(root,r.history.at(-1),'p').setAttribute('role','status');
     button(root,'Сбросить попытку','leave',()=>trialAct89('leave'));
   }
 }else{
   const weekly=info(root,'','section');weekly.className='jobRow87';
   info(weekly,'Испытание недели','h3');info(weekly,describe(v.week.settings),'p');
   info(weekly,'Новый бой в понедельник в 00:00 UTC. У всех одинаковый старт. Победа быстрее и с большим запасом здоровья выше в таблице.','small');
   button(weekly,'Начать испытание недели','weekly',()=>trialAct89('start',{mode:'weekly'}));
   if(v.personal)info(weekly,'Твой лучший результат: '+v.personal.turns+' ходов · '+v.personal.hp+' здоровья','strong');
   const leaders=info(weekly,'','details');
   info(leaders,'Таблица испытания','summary');
   if(!v.leaders.length)info(leaders,'Пока никто не прошёл.','p');
   for(const [i,p] of v.leaders.entries())info(leaders,(i+1)+'. '+p.name+' · '+p.turns+' ходов · '+p.hp+' здоровья','p');

   info(root,'Мастерская с кодом','h3');
   info(root,'Собери бой из готовых правил. Один код даёт всем один и тот же старт. На рейтинг и экономику не влияет.','p');
   const f=info(root,'','form');f.className='jobForm87';
   function select(title,key,items){
     const label=info(f,title,'label'),el=info(label,'','select');el.dataset.trialKey=key;
     for(const [id,title] of items){const option=info(el,title,'option');option.value=id}
     el.value=studio89[key];el.onchange=()=>{studio89[key]=el.value};
   }
   select('Карта','map',Object.entries(v.maps));
   select('Соперник','rival',Object.entries(v.rivals));
   select('Стиль','style',Object.entries(v.styles).map(([k,val])=>[k,val.name]));
   select('Лимит ходов','limit',v.limits.map(n=>[n,String(n)]));
   const publish=info(f,'Создать код','button');publish.type='submit';publish.disabled=trialsBusy89;
   f.onsubmit=e=>{e.preventDefault();trialAct89('publish',{...studio89,limit:Number(studio89.limit)})};
   const codes=info(root,'','div');codes.id='trialCodes89';
   for(const c of v.codes){
     const row=info(codes,'','section');row.className='jobRow87';
     info(row,describe(c.settings),'small');info(row,c.id,'code');
     button(row,'Пройти свой код','own-'+c.id,()=>trialAct89('start',{mode:'code',code:c.id}));
     button(row,'Скопировать код','copy-'+c.id,async()=>{
       try{await navigator.clipboard.writeText(c.id);$('trialsNotice89').textContent='Код скопирован.'}
       catch(_){$('trialsNotice89').textContent='Код: '+c.id}
     });
   }
   const join=info(root,'','form');join.className='jobForm87';
   const label=info(join,'Код друга','label'),input=info(label,'','input');input.required=true;
   input.minLength=10;input.maxLength=10;input.pattern='[a-fA-F0-9]{10}';input.value=studio89.code;
   input.dataset.trialKey='code';input.autocomplete='off';input.oninput=()=>{studio89.code=input.value};
   const start=info(join,'Пройти по коду','button');start.type='submit';start.disabled=trialsBusy89;
   join.onsubmit=e=>{ e.preventDefault(); if(join.reportValidity())trialAct89('start',{mode:'code',code:input.value.toLowerCase()}); };
 }
 d.scrollTop=scroll;
 if(focus)Array.from(root.querySelectorAll('[data-trial-key]')).find(el=>!el.disabled&&el.dataset.trialKey===focus)?.focus({preventScroll:true});
}
