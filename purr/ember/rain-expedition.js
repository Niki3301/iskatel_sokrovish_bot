let exp77=null,expEpoch77=0,expBusy77=false,expStamp77='',expNotice77='',expConfirm77=false;
function syncExp77(v){
 const old=exp77?.run?.id;
 exp77=v;
 if(old!==v.run?.id)expConfirm77=false;
 const dock=$('expOpen77');
 dock.hidden=practice||!(exp77.run||s?.rain?.quarter);
 dock.textContent=exp77.run?'Насосная · продолжить':'Вылазка · Насосная';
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
 }finally{expBusy77=false;expEpoch77++;renderExp77();pollWorld()}
}
function renderExp77(){
 const d=$('exp77');
 if(!d?.open)return;
 const root=$('expBody77'),v=exp77,m=v?.run;
 const near=m?.point&&s.region==='cradle'&&closeTo(...m.point);
 const start=v?.start&&s.region==='cradle'&&closeTo(...v.start);
 const sig=JSON.stringify([v,near,start,expBusy77,expNotice77,expConfirm77]);
 if(sig===expStamp77)return;
 expStamp77=sig;
 const scroll=d.scrollTop,focus=root.contains(document.activeElement)?document.activeElement?.dataset.expKey:'';
 root.replaceChildren();
 $('expNotice77').textContent=expNotice77;
 const button=(host,label,key,fn,disabled=false)=>{
   const b=regionButton(host,label,fn,'huntGold');
   b.dataset.expKey=key;b.disabled=disabled||expBusy77;return b;
 };
 const exec=(host,label,kind,data={},disabled=false,key=kind)=>button(host,label,key,()=>expAct77(kind,data),disabled);
 if(!v){info(root,'Сверяем контрольную точку…','p');return}
 if(!m){
   info(root,'Задвижки под рынком заедают. Три роли могут разделить работу, а в одиночку есть ручной обход.','p');
   if(!start)button(root,'К старой кузнице','go-start',()=>expRoute77(v.start),s.region!=='cradle');
   else{
     exec(root,'Идти одному','exp_start',{mode:'solo'},false,'solo');
     exec(root,'Начать группой','exp_start',{mode:'team'},!v.leader||v.size<2||v.size>3,'team');
     exec(root,'Начать штормовой маршрут','exp_start',{mode:'hard'},!v.leader||v.size<2||v.size>3,'hard');
   }
   info(root,'Для группы на 2–3 игроков создай отряд в «Игроках». Стартует лидер.','small');
 }else{
   info(root,v.modes[m.mode]+' · '+(m.phase==='route'?'Отметка '+(m.stage+1)+'/'+m.total:m.phase==='done'?'Пройдено':'Выбор ролей'),'h3');
   if(m.mode!=='solo'){
     const table=info(root,'','ul');table.className='expRoles77';
     for(const [i,p] of m.members.entries())info(table,p.name+(i===m.you?' · ты':'')+' · '+(v.roles[p.role]||'без роли')+
       (p.online?'':' · нет связи'),'li');
   }
   if(m.notice)info(root,m.notice,'p');
   if(m.phase==='lobby'){
     if(!start)button(root,'К старой кузнице','go-start',()=>expRoute77(v.start),s.region!=='cradle');
     else if(m.members[m.you].role)info(root,'Роль выбрана. Ждём остальных.','p');
     else for(const role of m.available)exec(root,v.roles[role],'exp_role',{role},false,'role-'+role);
     info(root,'Разведчик читает угрозу, механик ведёт клапаны, страж прикрывает. Если вас двое, свободную станцию берёт напарник.','small');
   }else if(m.phase==='route'){
     info(root,m.point[2],'strong');
     if(m.stage_hint)info(root,m.stage_hint,'p');
     if(m.kind!=='fight'&&m.mode!=='solo')info(root,'Станция: '+m.members[m.doer].name+' ('+v.roles[m.role]+')','small');
     if(!near)button(root,'К отметке','go-point',()=>expRoute77(m.point),s.region!=='cradle');
     if(m.kind==='fight'){
       info(root,'Волна '+(m.round+1)+'/'+m.rounds+' · Давление '+m.pressure+'/3','strong');
       if(m.called)info(root,m.called.side+' клапан · '+m.called.defense+(m.called.reverse?' · Обратная тяга: выбери противоположный клапан.':''),'p');
       else info(root,'Сначала разведчик подаёт сигнал.','p');
       if(m.ready.length)info(root,'Готово: '+m.ready.map(k=>v.roles[k]).join(' · '),'small');
     }
     if(near){
       const choices=info(root,'','div');choices.className='rainButtons76';
       if(m.allowed.includes('signal'))exec(choices,m.kind==='fight'?'Подать сигнал':'Прочитать отметку','exp_signal');
       if(m.allowed.includes('valve')){
         exec(choices,'Левый клапан','exp_valve',{value:'left'},false,'left-valve');
         exec(choices,'Правый клапан','exp_valve',{value:'right'},false,'right-valve');
       }
       if(m.allowed.includes('guard')){
         exec(choices,'Блок','exp_guard',{value:'block'},false,'block');
         exec(choices,'Уворот','exp_guard',{value:'dodge'},false,'dodge');
       }
       if(!m.allowed.length)info(root,'Ждём действие команды. Контрольная точка сохранена.','small');
     }
   }else{
     exec(root,m.mine_claimed?'Награда получена':'Забрать награду','exp_claim',{},m.mine_claimed);
     info(root,'Награда за каждый маршрут выдаётся один раз.','small');
   }
   if(m.phase==='done')exec(root,'Закрыть пройденную вылазку','exp_leave');
   else if(!expConfirm77)button(root,'Отменить вылазку','leave-check',()=>{expConfirm77=true;renderExp77()});
   else{
     info(root,m.mode==='solo'?'Прогресс этой вылазки будет сброшен.':'Вылазка завершится для всей команды.','p');
     exec(root,'Подтвердить отмену','exp_leave');
     button(root,'Продолжить вылазку','keep',()=>{expConfirm77=false;renderExp77()});
   }
 }
 d.scrollTop=scroll;
 if(focus)Array.from(root.querySelectorAll('button')).find(b=>!b.disabled&&b.dataset.expKey===focus)?.focus({preventScroll:true});
}
