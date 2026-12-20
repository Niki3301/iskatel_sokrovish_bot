let dispatch140Busy=false,dispatch140Stamp='',dispatch140Error='';
const dispatch140Phases=['hunt','chapel','sentry','deliver'];
const dispatch140Titles=['След у Соляной заводи','Часовня и проход','Дозорный у ворот','Груз Золе'];
const dispatch140Heading='Дозорный рейс';
function dispatch140HUD(){
 const b=$('dispatch140Open'),graph=$('dispatch140'),d=s?.dispatch140;
 if(!b||!graph)return;
 b.hidden=practice||!d||!(d.near||d.active||d.last);
 b.textContent=d?.active?'Дозорный рейс · '+(dispatch140Phases.indexOf(d.active.phase)+1)+'/4':dispatch140Heading;
 if(graph.open&&(!d||practice))graph.close();
 else if(graph.open)drawDispatch140();
}
function dispatch140Open(){
 if(practice||!s?.dispatch140)return;
 cancelStep();dispatch140Stamp='';dispatch140Error='';
 const d=$('dispatch140');
 if(!d.dataset.portraitReady&&!d.dataset.portraitRequested){
   d.dataset.portraitRequested='true';
   const image=new Image();
   image.onload=()=>{d.dataset.portraitReady='true'};
   image.src='ember/zola140.webp';
 }
 if(!d.open)d.showModal();
 drawDispatch140();
}
function dispatch140Walk(point){
 if(!Array.isArray(point)||!Number.isInteger(point[0])||!Number.isInteger(point[1]))return;
 $('dispatch140').close();
 navigateTo(point[0],point[1]);
}
async function dispatch140Action(kind,payload){
 if(dispatch140Busy||busy)return;
 dispatch140Busy=true;dispatch140Error='';drawDispatch140();
 try{
   if(!await act({kind:'patrol140_'+kind,...payload}))dispatch140Error=$('msg').textContent||'Действие не принято. Проверь текущий этап.';
 }finally{dispatch140Busy=false;drawDispatch140()}
}
function drawDispatch140(){
 const view=$('dispatch140'),body=$('dispatch140Body'),d=s?.dispatch140;
 if(!d||!view?.open||!body)return;
 const signature=JSON.stringify([d,dispatch140Busy,dispatch140Error]);
 if(signature===dispatch140Stamp)return;
 const focus=body.contains(document.activeElement)?document.activeElement?.dataset.patrolButton:'';
 const scroll=view.scrollTop;
 dispatch140Stamp=signature;body.replaceChildren();
 const button=(label,id,fn,disabled=false)=>{
   const b=regionButton(body,label,fn,'huntGold');b.type='button';b.dataset.patrolButton=id;b.disabled=disabled||dispatch140Busy;return b;
 };
 const r=d.active;
 if(!r){
   if(d.last){
     const result=info(body,'Приёмщик Зола','section');
     result.className='dispatchResult140';
     const photo=document.createElement('span');photo.className='dispatchPortrait140';
     photo.dataset.mood=d.last.choice==='spare'?'glad':'grave';photo.setAttribute('aria-hidden','true');
     result.prepend(photo);
     info(result,d.last.report,'p');
     const earned=d.last.reward||{coins:0,xp:0};
     info(result,d.last.paid?'Оплата: '+earned.coins+' монет, '+earned.xp+' опыта.':'Повторный рейс без оплаты.','small');
   }
   info(body,'Лиска отправляет донесение к кузнице. По дороге нужно прочитать след, пройти через часовню и разобрать угрозу у входа в Город.','p');
   const reward=d.reward||{coins:0,xp:0};
   info(body,d.paid_available?'Первый рейс за день: '+reward.coins+' монет и '+reward.xp+' опыта.':'Сегодня оплата выбрана. Можно повторить маршрут без оплаты.','small');
   if(!d.near)button('К Лиске за поручением','issuer',()=>dispatch140Walk(d.issuer),s.region!=='cradle');
   else for(const c of d.choices){
     button(c.label,c.key,()=>dispatch140Action('accept',{serial:d.serial,choice:c.key}));
     info(body,c.hint,'small');
   }
 }else{
   const i=dispatch140Phases.indexOf(r.phase),route=r.route,serial={id:r.id,rev:r.rev};
   const progress=info(body,'','ol');progress.className='dispatchSteps140';
   for(const [n,title] of dispatch140Titles.entries()){
     const li=info(progress,title,'li');
     if(n===i)li.setAttribute('aria-current','step');
     if(n<i)li.dataset.done='true';
   }
   const head=info(body,route.name,'h3');head.setAttribute('role','status');
   if(r.phase==='deliver'){
     const photo=document.createElement('span');photo.className='dispatchPortrait140';photo.dataset.mood='neutral';photo.setAttribute('aria-hidden','true');
     head.prepend(photo);
   }
   info(body,route.hint,'p');
   if(r.phase==='sentry'&&route.near)button('К дозорному','fight',()=>{view.close();rainOpen76(route.foe)});
   else if(r.phase==='deliver'&&route.near)button('Сдать груз Золе','deliver',()=>dispatch140Action('deliver',serial));
   else if(r.phase==='hunt'&&route.near)info(body,'След отмечен. Подойди к зверю и заверши выбранное действие в обычной боевой панели.','small');
   else button('Идти пешком','walk',()=>dispatch140Walk(route.point),s.region!=='cradle');
   button('Прервать рейс','abandon',()=>dispatch140Action('abandon',serial));
 }
 if(dispatch140Error)info(body,dispatch140Error,'p').setAttribute('role','alert');
 if(focus&&!dispatch140Busy)[...body.querySelectorAll('button:not([disabled])')].find(x=>x.dataset.patrolButton===focus)?.focus({preventScroll:true});
 view.scrollTop=scroll;
}
