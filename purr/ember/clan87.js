let clan87=null,clanBusy87=false,clanEpoch87=0,clanStamp87='',clanConfirm87='',clanName87='';
function syncClan87(v){
 if(v)clan87=v;
 const b=$('clanOpen87');
 if(!b)return;
 b.hidden=practice||!clan87;
 renderClan87();
}
function openClan87(){
 if(practice)return;
 cancelStep();releaseKeys();
 if(!$('clan87').open)$('clan87').showModal();
 clanStamp87='';clanConfirm87='';$('clanNotice87').textContent='';
 renderClan87();pollWorld();
}
function nearClan87(p){return s?.region==='cradle'&&s.hp>0&&closeTo(...p)}
async function clanAct87(op,args={}){
 if(clanBusy87||busy)return;
 clanBusy87=true;clanEpoch87++;renderClan87();
 try{
   const g=clan87?.group;
   if(await act({kind:'clan87_'+op,...(g?{clan:g.id,rev:g.rev}:{}),...args})){
     $('clanNotice87').textContent='Лагерь и штаб обновлены.';
     clanConfirm87='';
   }else $('clanNotice87').textContent=$('msg').textContent||'Действие не принято.';
 }finally{clanBusy87=false;clanEpoch87++;renderClan87();pollWorld()}
}
function renderClan87(){
 const d=$('clan87'),root=$('clanBody87');
 if(!d?.open)return;
 if(!clan87){root.textContent='Загружаем лагерь…';return}
 const {home,headquarters,group:g,invites,nearby,plans,roles,herbs,recipes}=clan87;
 const atHome=nearClan87(home.point),atHQ=nearClan87(headquarters);
 const sig=JSON.stringify([clan87,clanBusy87,clanConfirm87,s?.region,atHome,atHQ]);
 if(sig===clanStamp87)return;
 clanStamp87=sig;const scroll=d.scrollTop,focus=root.contains(document.activeElement)?document.activeElement?.dataset.clanKey:'';
 root.replaceChildren();
 const button=(host,label,key,fn,disabled=false)=>{
   const b=regionButton(host,label,fn,'huntGold');
   b.dataset.clanKey=key;b.disabled=disabled||clanBusy87;return b;
 };
 const go=(host,p,key)=>button(host,'К отметке: '+p[2],key,()=>{d.close();navigateTo(p[0],p[1])},s?.region!=='cradle');
 const act=(host,label,op,data={},disabled=false,key=op)=>button(host,label,key,()=>clanAct87(op,data),disabled);
 const verify=(host,label,op,args,key,caution)=>{
   if(clanConfirm87!==key)button(host,label,key,()=>{clanConfirm87=key;renderClan87()});
   else{
     info(host,caution,'small');
     act(host,'Подтвердить: '+label,op,args,false,key);
     button(host,'Назад',key+'back',()=>{clanConfirm87='';renderClan87()});
   }
 };
 const camp=info(root,'','section');camp.className='jobRow87';
 info(camp,'Личный лагерь','h3');
 info(camp,home.built?'Трофей: '+(home.choices[home.trophy]||'полка свободна'):'У костра можно устроить лагерь за две травы. Он не зависит от клана.','p');
 if(!atHome)go(camp,home.point,'fire');
 else if(!home.built)act(camp,'Обустроить лагерь','home_build',{},herbs<2);
 else{
   for(const [key,name] of Object.entries(home.choices))
      act(camp,'Выставить: '+name,'home_display',{trophy:key},home.trophy===key,'trophy-'+key);
   if(home.trophy)act(camp,'Освободить полку','home_display',{trophy:null});
   if(!Object.keys(home.choices).length)info(camp,'Полка ждёт трофеи из вылазок Чёрного дождя.','small');
 }
 const hq=info(root,'','section');hq.className='jobRow87';
 info(hq,g?'Штаб: '+g.name:'Штаб клана','h3');
 if(!atHQ)go(hq,headquarters,'hq');
 if(!g){
   for(const i of invites){
     info(hq,'Приглашение в «'+i.name+'»','strong');
     act(hq,'Вступить: '+i.name,'accept',{clan:i.id},false,'join-'+i.id);
     act(hq,'Отклонить: '+i.name,'decline',{clan:i.id},false,'decline-'+i.id);
   }
   if(atHQ){
     const f=info(hq,'','form');f.className='jobForm87';
     const l=info(f,'Имя клана','label'),input=info(l,'','input');input.required=true;
     input.minLength=3;input.maxLength=24;input.value=clanName87;input.dataset.clanKey='name';
     input.oninput=()=>{clanName87=input.value};
     const b=info(f,'Создать клан','button');b.type='submit';b.disabled=clanBusy87;b.dataset.clanKey='create';
     f.onsubmit=e=>{e.preventDefault();if(f.reportValidity())clanAct87('create',{name:input.value.trim()})};
   }
 }else{
   info(hq,roles[g.role]+' · Общий запас: '+g.stock+'/60 трав','strong');
   info(hq,'Запас тратится только на проекты штаба, его нельзя унести в личную сумку.','small');
   if(atHQ)act(hq,'Внести траву','give',{},!herbs||g.stock>=60);
   for(const [key,[price,name,detail]] of Object.entries(plans)){
     const label=g.projects.includes(key)?'Готово':'Нужно '+price+' трав';
     info(hq,name+' · '+label,'strong');info(hq,detail,'small');
     if(atHQ&&!g.projects.includes(key)&&['leader','keeper'].includes(g.role))
       act(hq,'Построить: '+name,'build',{project:key},g.stock<price,'build-'+key);
   }
   if(atHQ&&g.projects.includes('shop')){
     for(const [key,r] of Object.entries(recipes))act(hq,'Сделать: '+r.name,'make',{recipe:key},!r.ready,'make-'+key);
     button(hq,'Открыть доску заказов','orders',()=>{d.close();openJobs87()});
   }
   if(atHQ&&g.projects.includes('ring'))
     button(hq,'Войти в тренировку','training',()=>{d.close();openDojo71()});
   info(hq,'Состав','h3');
   for(const m of g.members){
     info(hq,m.name+' · '+roles[m.role]+(m.you?' · ты':''),'strong');
     if(g.role==='leader'&&!m.you){
       const title=m.role==='keeper'?'Снять полномочия: ':'Назначить интендантом: ';
       act(hq,title+m.name,'role',{id:m.id},false,'role-'+m.id);
       verify(hq,'Передать лидерство: '+m.name,'transfer',{id:m.id},'transfer-'+m.id,'Новый глава получит права приглашать и управлять ролями.');
     }
   }
   if(g.role==='leader'){
     for(const p of nearby.filter(p=>!g.members.some(m=>m.id===p.id)))
       act(hq,'Пригласить: '+p.name,'invite',{id:p.id},g.members.length>=8,'invite-'+p.id);
     if(g.members.length===1)
       verify(hq,'Расформировать клан','disband',{confirm:true},'disband','Постройки и остаток общего запаса будут удалены.');
   }else verify(hq,'Покинуть клан','leave',{},'leave','Личный лагерь останется, общий запас останется клану.');
 }
 d.scrollTop=scroll;
 if(focus)Array.from(root.querySelectorAll('[data-clan-key]')).find(el=>!el.disabled&&el.dataset.clanKey===focus)?.focus({preventScroll:true});
}
