let party68=null, partyPeers68=[], partyStamp68='', partyConnected68=true, partyNotice68='';
function partyConnection68(ok){
 if(ok===partyConnected68)return;
 partyConnected68=ok;
 partyStatus68();
}
function partyStatus68(){
 const bar=$('partyStatus68');
 if(bar)bar.textContent=partyConnected68?partyNotice68:'Связь потеряна. Группа и отметки останутся на сервере.';
}
function partyRouteShortcut68(panel){
 const trail=party68?.trail;
 if(!trail||trail.done||practice)return;
 const b=regionButton(panel,'Тропа дозора · '+(trail.step+1)+'/'+trail.total,()=>tab('team'),'huntGold');
 b.style.minHeight='44px';
}
function drawParty(next,players){
 const stepChanged=JSON.stringify(next.trail?.point)!==JSON.stringify(party68?.trail?.point);
 party68=next;partyPeers68=players;
 const trail=next.trail, here=trail?.point&&s.region===trail.zone&&closeTo(...trail.point);
 const start=s.region==='cradle'&&closeTo(0,0)&&s.hp>0, own=s.public_id;
 const candidates=(players||[]).filter(p=>!next.members.some(m=>m.id===p.id)).slice(0,6);
 const stamp=JSON.stringify([next,here,start,candidates.map(p=>[p.id,p.name])]);
 if(stepChanged&&s)routePanel();
 if(stamp===partyStamp68)return;
 partyStamp68=stamp;
 partyPanel.id='party68';
 partyPanel.replaceChildren();
 const section=info(partyPanel,'','section');section.className='homestead';
 info(section,'Группа · '+next.size+'/5'+(next.leader?' · Лидер':''),'h3');
 const status=info(section,'','small');status.id='partyStatus68';status.setAttribute('role','status');
 partyStatus68();
 function action(label,kind,extra={},disabled=false,parent=section){
   const b=regionButton(parent,label,async()=>{
     partyNotice68='';
     partyStatus68();
     if(!partyConnected68)return;
     const ok=await act({kind,...extra});
     partyNotice68=ok?(kind==='party_invite'?'Приглашение отправлено. Действует 60 секунд.':''):
       ($('msg').textContent||'Действие недоступно.');
     partyStatus68();
     await pollWorld();
   },'huntGold');
   b.disabled=disabled;b.style.minHeight='44px';return b;
 }
 for(const m of next.members)info(section,m.name+(m.id===own?' (ты)':'')+
    (m.leader?' · лидер':'')+(m.online?' · в сети':' · нет связи')+(m.marked?' · отметка ✓':''),'p');
 if(!next.size)info(section,'Пригласи игрока рядом. Вдвоём можно открыть Тропу дозора.','p');
 for(const i of next.invites){
   const row=info(section,'','div');
   info(row,i.name+' зовёт в группу','strong');
   action('Принять · '+i.name,'party_accept',{id:i.id},false,row);
   action('Отклонить · '+i.name,'party_decline',{id:i.id},false,row);
 }
 if((!next.size||next.leader&&next.size<5)&&(!trail||trail.done))
   for(const p of candidates)action('Пригласить · '+p.name,'party_invite',{id:p.id});
 if(next.size){
   info(section,'Тропа дозора','h3');
   if(trail?.done)info(section,'Маршрут пройден. Первая победа даёт каждому 18 опыта и 4 припаса.','p');
   if(trail?.point){
     const [x,y,label]=trail.point;
     info(section,(trail.step+1)+'/'+trail.total+' · '+label,'strong');
     info(section,'Отметились '+trail.ready+'/'+next.size+'. Переход откроется, когда все в сети и рядом.','p');
     if(s.region===trail.zone&&!here){
       const b=regionButton(section,'К отметке',()=>{tab('play');navigateTo(x,y)},'huntGold');
       b.style.minHeight='44px';
     }else if(here)action(trail.mine?'Сверить готовность':'Подтвердить отметку','party_trail_mark',{run:trail.run,step:trail.step});
     else info(section,'Маршрут проходит в Зелёной колыбели.','small');
   }else if(next.leader){
     action(trail?.done?'Пройти снова без повторной награды':'Начать Тропу дозора','party_trail_start',{},!start);
     if(!start)info(section,'Для старта подойди к костру в Зелёной колыбели.','small');
   }else if(!trail)info(section,'Маршрут начинает лидер у костра в Колыбели.','small');
   action('Покинуть группу','party_leave');
 }
}
