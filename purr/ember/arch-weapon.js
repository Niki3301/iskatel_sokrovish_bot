let archWeaponBusy=false,archWeaponNotice='',archWeaponStamp='',archWeaponFx='',archWeaponFocus='',archWeaponScreen='';
function archWeaponHUD(){
 const b=$('archWeaponOpen');
 if(!b)return;
 const data=s?.archWeapon;
 b.hidden=practice||!data?.accessible;
 b.textContent=data?.run?.status==='active'?'Продолжить оружейную пробу':'Оружейная проба у арки';
 if($('archWeapon').open&&(!data?.accessible||practice))$('archWeapon').close();
 archWeaponRender();
}
function archWeaponOpenUI(){
 if(practice||!s?.archWeapon?.accessible)return;
 cancelStep();archWeaponNotice='';archWeaponStamp='';archWeaponFx='';archWeaponFocus='';archWeaponScreen='';
 const d=$('archWeapon');
 if(!d.open)d.showModal();
 archWeaponRender();
}
async function archWeaponAction(kind,data={}){
 if(archWeaponBusy||busy)return;
 const r=s.archWeapon?.run;
 const serial=r?{run:r.id,rev:r.rev}:{};
 archWeaponBusy=true;archWeaponNotice='';archWeaponRender();
 try{
   if(await act({kind:'arch_weapon_'+kind,...serial,...data})){
     if(kind==='turn'){
       const frame=s.archWeapon?.run;
       if(frame)archWeaponFx=frame.id+'/'+frame.rev;
       dojoSound72(data.action);
     }
   }else archWeaponNotice=$('msg').textContent||'Ход не принят. Открой пробу снова.';
 }finally{archWeaponBusy=false;archWeaponRender()}
}
function archWeaponRender(){
 const d=$('archWeapon'),data=s?.archWeapon;
 if(!data||!d?.open)return;
 const root=$('archWeaponBody'),r=data.run;
 const sig=JSON.stringify([data,archWeaponBusy,archWeaponNotice,archWeaponFx]);
 if(sig===archWeaponStamp)return;
 if(root.contains(document.activeElement)&&document.activeElement?.dataset.archWeaponKey)
   archWeaponFocus=document.activeElement.dataset.archWeaponKey;
 const nextScreen=r?r.id+'/'+r.status:'menu',changed=nextScreen!==archWeaponScreen;
 archWeaponScreen=nextScreen;
 const scroll=changed?0:d.scrollTop;
 let focusGuide;
 archWeaponStamp=sig;root.replaceChildren();
 const button=(host,label,key,kind,payload={},disabled=false)=>{
   const b=regionButton(host,label,()=>archWeaponAction(kind,payload),'huntGold');
   b.type='button';b.dataset.archWeaponKey=key;b.disabled=disabled||archWeaponBusy;
   return b;
 };
 if(!r||r.status!=='active'){
   const heading=r?.status==='passed'?r.done:r?.status==='retry'?'Приём не получился. Попробуй ещё раз.':'Три приёма против одного сторожа';
   focusGuide=info(root,heading,'strong');focusGuide.setAttribute('role','status');
   if(r?.history.length)info(root,r.history.at(-1),'p');
   info(root,'Это проба приёмов: здоровье героя, добыча и рейтинг не изменятся.','p');
   if(r?.status==='retry')button(root,'Повторить попытку','retry','start',{kit:r.kit});
   const list=info(root,'','div');list.className='dojoStyles71 dojoKits85';
   for(const kit of data.drills){
     const card=info(list,'','section');card.dataset.style=kit.base;
     figure72(card,kit.base,kit.key);
     info(card,kit.lesson,'small');
     button(card,kit.label,kit.key,'start',{kit:kit.key});
     if(data.completed.includes(kit.key))info(card,'Пройдено','small');
   }
   if(data.completed.length===3)info(root,'Все три оружия испытаны.','strong');
 }else{
   info(root,r.label+' · шаг '+(r.rev+1)+'/'+r.total,'p');
   const vitals=info(root,'','div');vitals.className='dojoVitals71';
   info(vitals,'Ты · '+r.hp+'/'+r.max_hp,'strong');
   info(vitals,'Сторож · '+r.enemy_hp+'/'+r.max_enemy_hp,'strong');
   if(r.prepared==='recover')info(root,'Восстановление: только шаг или блок.','strong').className='dojoPrep85';
   if(r.prepared==='hammer')info(root,'Молот поднят. Шаг или блок сбросит замах.','strong').className='dojoPrep85';
   info(root,r.forecast.kind==='open'?'Сторож открыт':r.forecast.label,'strong').className='dojoWarn71';
   info(root,r.forecast.hint,'small');
   focusGuide=info(root,r.guide,'p');focusGuide.setAttribute('role','status');
   const board=info(root,'','div');
   board.className='dojoBoard71';board.dataset.pattern=r.forecast.kind;
   board.setAttribute('role','group');board.setAttribute('aria-label','Поле оружейной пробы');
   if(r.prepared)board.dataset.prepared=r.prepared;
   if(archWeaponFx===r.id+'/'+r.rev&&r.fx)board.dataset.move=r.fx.key;
   for(let x=0;x<r.cells;x++){
     const cell=info(board,'','div'),p=x===r.player,enemy=x===r.rival,warning=r.forecast.tiles.includes(x);
     cell.className='dojoCell71'+(warning?' danger71':'')+(p?' active71':'')+(enemy?' rival71':'');
     cell.dataset.style=r.style;
     cell.setAttribute('aria-label','Клетка '+(x+1)+(p?', ты':'')+(enemy?', сторож':'')+(warning?', опасно':''));
     if(warning||enemy&&r.forecast.kind==='open')dojoCue72(cell,r.forecast.kind);
     if(p)figure72(cell,r.style,r.kit);
     else if(enemy){
       cell.dataset.archSentry='';
       const fallback=figure72(cell,'rival');
       fallback.dataset.archSentryFallback='';
       if(typeof archWeaponPaintSentry==='function')archWeaponPaintSentry(cell,r);
     }else info(cell,warning?'!':'·','b');
     info(cell,p?'Ты':enemy?'Сторож':String(x+1),'small');
   }
   const moves=info(root,'','div');moves.className='dojoMoves71';
   for(const m of r.moves)button(moves,m.label,m.key,'turn',{action:m.key},!m.allowed).title=m.note;
   if(r.history.length)info(root,r.history.at(-1),'p');
   button(root,'Начать заново','retry','start',{kit:r.kit});
 }
 if(r)button(root,'Прервать попытку','leave','leave');
 if(archWeaponNotice)info(root,archWeaponNotice,'p').setAttribute('role','alert');
 if(!archWeaponBusy&&archWeaponFocus){
   const same=[...root.querySelectorAll('button:not([disabled])')].find(x=>x.dataset.archWeaponKey===archWeaponFocus);
   if(same&&!changed)same.focus({preventScroll:true});
   else if(focusGuide){focusGuide.tabIndex=-1;focusGuide.focus({preventScroll:true});archWeaponFocus=''}
 }
 d.scrollTop=scroll;
}
