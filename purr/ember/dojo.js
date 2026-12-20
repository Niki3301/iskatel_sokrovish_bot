let dojoBusy71=false,dojoStamp71='',dojoNotice71='',dojoEffect72='';
function openDojo71(){
 if(!s?.dojo||practice){$('msg').textContent='Для тренировки нужен игровой сервер.';return}
 releaseKeys();target=null;routeState();
 const d=$('dojo71');
 if(!d.open)d.showModal();
 dojoStamp71='';dojoNotice71='';dojoEffect72='';
 renderDojo71();
}
function renderDojo71(){
 const d=$('dojo71'),data=s?.dojo;
 if(!data||!d?.open)return;
 const root=$('dojoBody71'),r=data.run;
 d.classList.toggle('dojoLow72',quality==='low'||reduced);
 const active=root.contains(document.activeElement)?document.activeElement?.dataset.dojokey:'';
 const sig=JSON.stringify([r,dojoBusy71,dojoNotice71]);
 if(sig===dojoStamp71)return;
 dojoStamp71=sig;root.replaceChildren();
 function play(label,action,style,disabled,where=root){
   const b=regionButton(where,label,async()=>{
     if(dojoBusy71||busy)return;
     const a=r?{run:r.id,rev:r.rev}:{};
     if(style)a.style=style;
     if(r?.result&&style){
       // A finished session may be replaced without affecting the world.
       delete a.run;delete a.rev;
     }
     if(action)a.action=action;
     a.kind=style?'dojo_start':action?'dojo_turn':'dojo_exit';
     dojoNotice71='';dojoEffect72='';
     dojoBusy71=true;renderDojo71();
     try{
       if(!await act(a)){dojoNotice71='Ход не принят. Если связь оборвалась, обнови страницу.';await pollWorld()}
       else if(action){
         const frame=s.dojo?.run;
         if(frame)dojoEffect72=frame.id+'/'+frame.rev;
         dojoSound72(action);
       }
     }finally{dojoBusy71=false;renderDojo71()}
   },'huntGold');
   b.dataset.dojokey=style||action||'exit';b.disabled=disabled||dojoBusy71;
   return b;
 }
 if(!r||r.result){
   if(r){
     info(root,r.result==='win'?'Тренировка выиграна':'Тренировка окончена','h3');
     info(root,r.result==='win'?'Здоровье и награды основного мира не менялись.':'Попробуй другой стиль или другой ответ на замах.','p');
   }else info(root,'Наставник · тренировочный бой. Снаряжение и рейтинг здесь не действуют.','p');
   const styles=info(root,'','div');styles.className='dojoStyles71';
   for(const [key,w] of Object.entries(data.styles)){
     const row=info(styles,'','section');row.dataset.style=key;
     figure72(row,key);
     info(row,w.name,'strong');
     info(row,w.hint,'small');
     play('Тренироваться: '+w.name,null,key,false,row);
   }
   if(Object.keys(data.kits||{}).length){
     info(root,'Шесть специализаций','h3');
     info(root,'Открыты с первого боя. На сюжет и рейтинг выбор не влияет.','p');
     const kits=info(root,'','div');kits.className='dojoStyles71 dojoKits85';
     for(const [key,w] of Object.entries(data.kits)){
       const row=info(kits,'','section');row.dataset.style=w.base;
       figure72(row,w.base,key);info(row,w.glyph+' '+w.weapon,'small').className='dojoWeapon85';
       info(row,w.name,'strong');info(row,w.hint,'small');
       play('Тренироваться: '+w.name,null,key,false,row);
     }
   }
 }else{
   const kit=data.kits?.[r.kit], style=kit||data.styles[r.style], th=info(root,'','div');th.className='dojoVitals71';
   for(const [name,value,max] of [[style.name,r.hp,r.max_hp],['Наставник',r.enemy_hp,r.max_enemy_hp]]){
     const n=info(th,'','div');info(n,name+' · '+value+'/'+max,'strong');
     const m=info(n,'','progress');m.value=value;m.max=max;m.setAttribute('aria-label',name+' · здоровье');
   }
   info(root,'Ход '+(r.rev+1)+'/'+r.max_turns+' · '+r.charge_name+': '+(r.charge?'готов':'нет'),'small');
   if(kit)info(root,kit.glyph+' '+kit.weapon,'small').className='dojoWeapon85';
   if(r.prepared==='hammer')info(root,'Молот поднят. Шаг или блок отменит удар.','strong').className='dojoPrep85';
   if(r.prepared==='recover')info(root,'Восстановление: только шаг или блок.','strong').className='dojoPrep85';
   const warn=info(root,r.forecast.label,'strong');warn.className='dojoWarn71';
   info(root,r.forecast.hint,'small');
   const board=info(root,'','div');board.className='dojoBoard71';board.setAttribute('role','group');board.setAttribute('aria-label','Поле боя');
   board.dataset.pattern=r.forecast.kind;
   const played=dojoEffect72===r.id+'/'+r.rev?r.fx:null;
   if(played)board.dataset.move=played.key;
   if(r.prepared)board.dataset.prepared=r.prepared;
   for(let x=0;x<r.cells;x++){
     const cell=info(board,'','div'),p=x===r.player,enemy=x===r.rival,warning=r.forecast.tiles.includes(x);
     cell.className='dojoCell71'+(warning?' danger71':'')+(p?' active71':'')+(enemy?' rival71':'');
     cell.dataset.style=r.style;
     cell.setAttribute('aria-label','Клетка '+(x+1)+(p?', ты':'')+(enemy?', наставник':'')+(warning?', опасно':''));
     if(warning||enemy&&r.forecast.kind==='open')dojoCue72(cell,r.forecast.kind);
     if(p||enemy)figure72(cell,p?r.style:'rival',p?r.kit:null);
     else if((played?.key==='decoy'&&x===played.from_cell)||x===r.shadow){
       figure72(cell,'echo').classList.add('dojoAfter72');cell.setAttribute('aria-label','Клетка '+(x+1)+', ложный след');
     }else info(cell,warning?'!':'·','b');
     info(cell,p?'Ты':enemy?'Цель':String(x+1),'small');
   }
   const moves=info(root,'','div');moves.className='dojoMoves71';
   for(const m of r.moves){
     const b=play(m.label,m.key,null,!m.allowed,moves);
     b.title=m.note;
     if(m.key===active&&m.allowed&&!dojoBusy71)b.focus({preventScroll:true});
   }
   const kitAction=r.moves.find(m=>kit?.move[0]===m.key||m.key==='slam'||m.key==='return_shade');
   if(kitAction)info(root,kitAction.note,'small');
   const help=info(root,'','details');
   info(help,'Как работают приёмы','summary');
   for(const m of r.moves)if(!['left','right','strike','brace'].includes(m.key))info(help,m.label+': '+m.note,'small');
   const recap=info(root,r.history.at(-1)||'Стиль выбран. Сначала посмотри на отмеченные клетки.','p');
   recap.setAttribute('role','status');
   if(played)recap.dataset.effect=played.key;
   play('Закончить тренировку');
 }
 if(dojoNotice71)info(root,dojoNotice71,'p').setAttribute('role','alert');
}
