let fieldKit86="hunter";
let exp77=null,expEpoch77=0,expBusy77=false,expStamp77='',expNotice77='',expConfirm77=false;
function syncExp77(v){
 const old=exp77?.run?.id;
 exp77=v;
 if(old!==v.run?.id)expConfirm77=false;
 const dock=$('expOpen77');
 const field=s?.field86Panel?.run;
 dock.hidden=practice||!(field||exp77.run||s?.rain?.quarter);
 dock.textContent=exp77.run?(exp77.run.hunt?'Охота Пушка · продолжить':'Насосная · продолжить'):
   field?'Вылазка · '+field.title:
   s?.rain?.quarter==='canals'?'Охота Пушка':'Вылазки Чёрного дождя';
 renderExp77();
}
function openExp77(){
 if(practice||!s)return;
 if($('rain76').open)$('rain76').close();
 cancelStep();expNotice77='';expStamp77='';expConfirm77=false;
 if(!$('exp77').open)$('exp77').showModal();
 renderExp77();pollWorld();
}
function expRoute77(p){
 $('exp77').close();navigateTo(p[0],p[1]);
}
async function expAct77(kind,extra={}){
 if(expBusy77)return;
 expBusy77=true;expEpoch77++;expNotice77='';renderExp77();
 const m=exp77.run;
 try{
   if(!await act({kind,...(m?{run:m.id,rev:m.rev}:{}),...extra}))
     expNotice77=$('msg').textContent||'Действие не принято.';
 }finally{if(kind==='field86_leave')expConfirm77=false;expBusy77=false;expEpoch77++;renderExp77();pollWorld()}
}
function renderExp77(){
 const d=$('exp77');
 if(!d?.open)return;
 const root=$('expBody77'),v=exp77,m=v?.run;
 const near=m?.point&&s.region==='cradle'&&closeTo(...m.point);
 const start=v?.start&&s.region==='cradle'&&closeTo(...v.start);
 const huntStart=v?.hunt_start&&s.region==='cradle'&&closeTo(...v.hunt_start);
 const field=s?.field86Panel;
 const sig=JSON.stringify([v,field,s.region,near,start,huntStart,expBusy77,expNotice77,expConfirm77]);
 if(sig===expStamp77)return;
 expStamp77=sig;
 const scroll=d.scrollTop,focus=root.contains(document.activeElement)?document.activeElement?.dataset.expKey:'';
 root.replaceChildren();
 $('expNotice77').textContent=expNotice77;
 $('expTitle77').textContent=m?.hunt?'Зверь из отстойника':m?'Насосная под рынком':'Вылазки Чёрного дождя';
 const button=(host,label,key,fn,disabled=false)=>{
   const b=regionButton(host,label,fn,'huntGold');
   b.dataset.expKey=key;b.disabled=disabled||expBusy77;return b;
 };
 const exec=(host,label,kind,data={},disabled=false,key=kind)=>button(host,label,key,()=>expAct77(kind,data),disabled);
 if(!v){info(root,'Сверяем контрольную точку…','p');return}
 if(!m){
   if(field&&s?.region==='cradle'){
     renderField86(root,field,button,exec);
     if(field.run){
       $('expTitle77').textContent=field.run.title;
       d.scrollTop=scroll;
       if(focus)Array.from(root.querySelectorAll('button')).find(b=>!b.disabled&&b.dataset.expKey===focus)?.focus({preventScroll:true});
       return;
     }
   }
   info(root,'Насосная под рынком','h3');
   info(root,'Задвижки под рынком заедают. Три роли могут разделить работу, а в одиночку есть ручной обход.','p');
   if(!start)button(root,'К старой кузнице','go-start',()=>expRoute77(v.start),s.region!=='cradle');
   else{
     exec(root,'Идти одному','exp_start',{mode:'solo'},false,'solo');
     exec(root,'Начать группой','exp_start',{mode:'team'},!v.leader||v.size<2||v.size>3,'team');
     exec(root,'Начать штормовой маршрут','exp_start',{mode:'hard'},!v.leader||v.size<2||v.size>3,'hard');
   }
   info(root,'Зверь из отстойника','h3');
   info(root,'Пушок нашёл свежий след. Найди логово и выведи раненого к лестнице.','p');
   if(!huntStart)button(root,'К Канатнице','go-hunt',()=>expRoute77(v.hunt_start),s.region!=='cradle');
   else{
     exec(root,'Охотиться одному','exp_start',{mode:'hunt_solo'},false,'hunt-solo');
     exec(root,'Охотиться отрядом','exp_start',{mode:'hunt_team'},!v.leader||v.size<2||v.size>3,'hunt-team');
   }
   info(root,'Для группы на 2–3 игроков создай отряд в «Игроках». Стартует лидер.','small');
 }else{
   info(root,v.modes[m.mode]+' · '+(m.phase==='route'?'Отметка '+(m.stage+1)+'/'+m.total:m.phase==='done'?'Пройдено':'Выбор ролей'),'h3');
   if(!['solo','hunt_solo'].includes(m.mode)){
     const table=info(root,'','ul');table.className='expRoles77';
     for(const [i,p] of m.members.entries())info(table,p.name+(i===m.you?' · ты':'')+' · '+(v.roles[p.role]||'без роли')+
       (p.online?'':' · нет связи'),'li');
   }
   if(m.notice)info(root,m.notice,'p');
   if(m.phase==='lobby'){
     if(!start)button(root,m.hunt?'К Канатнице':'К старой кузнице','go-start',()=>expRoute77(v.start),s.region!=='cradle');
     else if(m.members[m.you].role)info(root,'Роль выбрана. Ждём остальных.','p');
     else for(const role of m.available)exec(root,v.roles[role],'exp_role',{role},false,'role-'+role);
     info(root,m.hunt?'Разведчик ищет следы, механик ведёт крюк и эвакуацию, страж прикрывает. Вдвоём одну станцию придётся взять дополнительно.':'Разведчик читает угрозу, механик ведёт клапаны, страж прикрывает. Если вас двое, свободную станцию берёт напарник.','small');
   }else if(m.phase==='route'){
     info(root,m.point[2],'strong');
     if(m.stage_hint)info(root,m.stage_hint,'p');
     if(m.kind!=='fight'&&!['solo','hunt_solo'].includes(m.mode))info(root,'Станция: '+m.members[m.doer].name+' ('+v.roles[m.role]+')','small');
     if(!near)button(root,'К отметке','go-point',()=>expRoute77(m.point),s.region!=='cradle');
     if(m.kind==='fight'){
       info(root,(m.hunt?m.attack+' · Фаза ':'Волна ')+(m.round+1)+'/'+m.rounds+' · Давление '+m.pressure+'/3','strong');
       if(m.called)info(root,m.called.side+(m.hunt?' след · ':' клапан · ')+m.called.defense+(m.called.reverse?(m.hunt?' · След отражён в воде: закрепи крюк с противоположной стороны.':' · Обратная тяга: выбери противоположный клапан.') :''),'p');
       else info(root,'Сначала разведчик подаёт сигнал.','p');
       if(m.ready.length)info(root,'Готово: '+m.ready.map(k=>v.roles[k]).join(' · '),'small');
     }
     if(near){
       const choices=info(root,'','div');choices.className='rainButtons76';
       if(m.allowed.includes('signal'))exec(choices,m.kind==='fight'?'Подать сигнал':'Прочитать отметку','exp_signal');
       if(m.allowed.includes('track'))exec(choices,'Пустить Пушка по следу','exp_signal');
       if(m.allowed.includes('rescue'))exec(choices,'Вывести раненого','exp_signal');
       if(m.allowed.includes('valve')){
         exec(choices,m.hunt?'Крюк слева':'Левый клапан','exp_valve',{value:'left'},false,'left-valve');
         exec(choices,m.hunt?'Крюк справа':'Правый клапан','exp_valve',{value:'right'},false,'right-valve');
       }
       if(m.allowed.includes('guard')){
         exec(choices,'Блок','exp_guard',{value:'block'},false,'block');
         exec(choices,'Уворот','exp_guard',{value:'dodge'},false,'dodge');
       }
       if(!m.allowed.length)info(root,'Ждём действие команды. Контрольная точка сохранена.','small');
     }
   }else{
     exec(root,m.mine_claimed?'Награда получена':'Забрать награду','exp_claim',{},m.mine_claimed);
     info(root,m.hunt?'Первая награда общая для соло и отряда.':'Награда за каждый маршрут выдаётся один раз.','small');
   }
   if(m.phase==='done')exec(root,'Закрыть пройденную вылазку','exp_leave');
   else if(!expConfirm77)button(root,'Отменить вылазку','leave-check',()=>{expConfirm77=true;renderExp77()});
   else{
     info(root,['solo','hunt_solo'].includes(m.mode)?'Прогресс этой вылазки будет сброшен.':'Вылазка завершится для всей команды.','p');
     exec(root,'Подтвердить отмену','exp_leave');
     button(root,'Продолжить вылазку','keep',()=>{expConfirm77=false;renderExp77()});
   }
 }
 d.scrollTop=scroll;
 if(focus)Array.from(root.querySelectorAll('button')).find(b=>!b.disabled&&b.dataset.expKey===focus)?.focus({preventScroll:true});
}

function renderField86(root,f,button,exec){
 const section=info(root,'','section');section.className='field86Panel';
 const r=f.run;
 const route=(host,point,key)=>button(host,'К отметке: '+point[2],key,()=>expRoute77(point));
 if(r){
   fieldSilhouette86(section,r);
   info(section,'Комплект: '+r.kit,'strong');
   info(section,r.hint,'p');
   if(r.notice)info(section,r.notice,'p').setAttribute('role','status');
   for(const action of r.options){
     const line=info(section,'','div');line.className='field86Row';
     info(line,action.point[2],'strong');
     if(action.near)exec(line,action.label,'field86_step',{ticket:r.id,rev:r.rev,step:action.key},false,'field-'+action.key);
     else route(line,action.point,'walk-'+action.key);
   }
   if(r.phase==='done')exec(section,'Закрыть маршрут','field86_leave',{ticket:r.id,rev:r.rev});
   else if(!expConfirm77)button(section,'Покинуть маршрут','field-exit',()=>{expConfirm77=true;renderExp77()});
   else {
     info(section,'При выходе потеряется прогресс текущей вылазки.','p');
     exec(section,'Подтвердить выход','field86_leave',{ticket:r.id,rev:r.rev});
     button(section,'Остаться','field-keep',()=>{expConfirm77=false;renderExp77()});
   }
   return;
 }
 info(section,'Полевые вылазки · соло','h3');
 const label=info(section,'Комплект для вылазки ','label');
 const kits=info(label,'','select');kits.setAttribute('aria-label','Полевой комплект');
 for(const [id,[name]] of Object.entries(f.kits)){
   const option=info(kits,name,'option');option.value=id;
 }
 kits.value=fieldKit86;
 const detail=info(section,f.kits[fieldKit86][1],'p');detail.setAttribute('role','status');
 kits.onchange=()=>{fieldKit86=kits.value;detail.textContent=f.kits[fieldKit86][1]};
 for(const e of f.entries){
   const line=info(section,'','div');line.className='field86Row';
   info(line,e.title+(e.won?' · тренировочный повтор':''),'strong');
   info(line,e.detail,'p');
   if(e.near)button(line,'Начать: '+e.title,'start-'+e.key,()=>expAct77('field86_start',{boss:e.key,kit:fieldKit86}));
   else route(line,e.point,'start-'+e.key);
 }
}

function fieldSilhouette86(host,run){
 const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');
 svg.setAttribute('viewBox','0 0 170 58');
 svg.setAttribute('aria-hidden','true');
 svg.classList.add('field86Mark');svg.dataset.phase=run.phase;svg.dataset.boss=run.boss;
 const outline=run.boss==='runner'
   ? 'M15 39q6-19 22-13l18 5 17-11 20 2 10-10 12 5 4 14-9 5-15-2-9 9 14 7-5 5-19-9-18 2-11-8-12 9H21l7-9-9 2Z'
   : 'M53 51l-9-14 3-19 16-8 9-7 12 9 15-7 15 13 8 19-9 14-20-4-10 9-12-9Z';
 const tell=run.boss==='runner'
   ? (run.phase==='net'?'M128 17l30 30m-21-30 21 21m-30-10 20 20m-20-5 23-25m-9 30 18-21':'M128 25h29l-7-7m7 7-7 7M132 45h27')
   : (['core','report','done'].includes(run.phase)?'M83 16l13 17-13 13-13-13Z':
      run.phase==='shock'?'M28 11l-9 13h8l-8 13m124-27-9 13h8l-8 13':'M31 13v33M133 13v33M73 33h20');
 for(const [d,kind] of [[outline,'shape'],[tell,'tell']]){
   const p=document.createElementNS(ns,'path');p.setAttribute('d',d);p.classList.add(kind);svg.append(p);
 }
 host.append(svg);
}
