let actingRaid63=false,raidUntil63=0,raidPaint63='';
function nearRaid63(){
 return !!(raidState&&s?.region==='cradle'&&closeTo(6,5)&&s.hp&&!s.echo&&!s.moon&&!s.hunts?.run&&!s.bell?.battle&&s.embers.lane===null);
}
function raidGround63(ctx){
 const [x,y]=iso(6,5);
 ctx.save();
 ellipseOn(ctx,x,y,76,43,'#161e2ddb');
 ellipseOn(ctx,x,y,57,32,'#59462e');
 ellipseOn(ctx,x,y,51,28,'#222536');
 for(let i=0;i<12;i++){
   const a=i*Math.PI/6;
   ellipseOn(ctx,x+68*Math.cos(a),y+37*Math.sin(a),6,4,i%3===0?'#f8cb70':'#af8e64');
 }
 ctx.restore();
}
function openRaid63(){
 if(!nearRaid63())return;
 let dialog=$('raidBook63');
 if(!dialog){
   dialog=document.createElement('dialog');dialog.id='raidBook63';
   dialog.setAttribute('aria-labelledby','raidTitle63');document.body.append(dialog);
   const header=info(dialog,'','header');
   info(header,'Круг Древнего зверя','h2').id='raidTitle63';
   regionButton(header,'Выйти с арены',()=>dialog.close());
   info(dialog,'','section').id='raidBody63';
   const notice=info(dialog,'','p');notice.id='raidNotice63';notice.setAttribute('role','status');
 }
 if(dialog.open)return;
 releaseKeys();target=null;freeGoal=null;routeState();
 $('raidNotice63').textContent='';raidPaint63='';
 dialog.showModal();renderRaid63();
}
function renderRaid63(){
 const dialog=$('raidBook63');
 if(!dialog?.open)return;
 if(!nearRaid63()){dialog.close();return}
 const {hp,max_hp,round,turn,warning,participants}=raidState;
 const rearming=Date.now()<raidUntil63;
 const trophy=s.camp?.recipes?.find(r=>r.key==='raid');
 const stamp=[hp,round,turn,participants,actingRaid63,rearming,trophy?.state].join('/');
 if(raidPaint63===stamp)return;
 raidPaint63=stamp;
 const body=$('raidBody63');body.replaceChildren();
 const seal=info(body,'','div');seal.className='raidSeal63';seal.ariaHidden='true';
 seal.textContent=hp?(warning?'!':'✦'):'✓';
 seal.classList.toggle('warn',warning&&hp>0);
 info(body,'Раунд '+round+' · Участников боя: '+participants,'small');
 info(body,hp?'Древний зверь: '+hp+'/'+max_hp+' HP':'Зверь повержен. Участники получили награду за вклад.','strong');
 if(trophy)info(body,trophy.state==='missing'?'Первый трофей за вклад в победу: '+trophy.trophy:
   trophy.state==='held'?trophy.trophy+' в сумке трофеев. Рецепт доступен в кузнице.':
   'Трофей этого зверя уже использован в кузнице.','small');
 const meter=info(body,'','progress');meter.max=max_hp;meter.value=hp;meter.setAttribute('aria-label','Здоровье Древнего зверя');
 if(!hp){info(body,'Новый зверь появится через полторы минуты после победы.','small');return}
 info(body,warning?'Зверь поднялся на дыбы. Парируй, чтобы смягчить удар.':'Зверь открыт. Удачный удар двигает бой вперёд для всей группы.','p');
 if(rearming)info(body,'Восстанавливаешь стойку…','small');
 const buttons=info(body,'','div');
 for(const [kind,label] of [['raid_attack','Ударить'],['raid_guard','Парировать']]){
   const btn=regionButton(buttons,label,async()=>{
     if(actingRaid63||busy)return;
     actingRaid63=true;
     renderRaid63();
     try{
       const done=await act({kind,round,turn});
       if(done){raidUntil63=Date.now()+2000;setTimeout(renderRaid63,2010)}
       $('raidNotice63').textContent=done?'Вклад: '+s.raid_hit+' урона.':$('msg').textContent||'Подожди следующего хода.';
       await pollWorld();
     }finally{actingRaid63=false;renderRaid63()}
   });
   btn.disabled=actingRaid63||rearming||kind==='raid_guard'&&!warning;
 }
}
