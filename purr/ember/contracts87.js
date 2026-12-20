let jobs87=null,jobBusy87=false,jobEpoch87=0,jobConfirm87='',jobStamp87='',jobDraft87={recipe:'salve',dest:'depot',price:'12',nonce:''};
function jobNear87(p){
 return s?.region==='cradle'&&s.hp>0&&closeTo(...p);
}
function jobKey87(){
 const bytes=new Uint8Array(12);crypto.getRandomValues(bytes);
 return [...bytes].map(x=>x.toString(16).padStart(2,'0')).join('');
}
function syncJobs87(v){
 if(v)jobs87=v;
 const b=$('jobsOpen87');
 if(!b)return;
 b.hidden=practice||!jobs87;
 renderJobs87();
}
function openJobs87(){
 if(practice)return;
 cancelStep();releaseKeys();
 if(!$('jobs87').open)$('jobs87').showModal();
 jobStamp87='';jobConfirm87='';$('jobsNotice87').textContent='';
 renderJobs87();pollWorld();
}
function walkJobs87(p){
 $('jobs87').close();navigateTo(p[0],p[1]);
}
async function jobAct87(kind,args={}){
 if(jobBusy87||busy)return;
 jobBusy87=true;jobEpoch87++;renderJobs87();
 try{
   if(await act({kind:'job87_'+kind,...args})){
     $('jobsNotice87').textContent=s.events?.at(-1)||'Заказ обновлён.';
     if(kind==='create')jobDraft87.nonce='';
     jobConfirm87='';
   }else $('jobsNotice87').textContent=$('msg').textContent||'Действие не принято.';
 }finally{jobEpoch87++;jobBusy87=false;renderJobs87();pollWorld()}
}
function renderJobs87(){
 const d=$('jobs87'),root=$('jobsBody87');
 if(!d?.open)return;
 if(!jobs87){root.textContent='Загружаем заказы…';return}
 const {board,places,recipes,mine,available}=jobs87, atBoard=jobNear87(board);
 const sig=JSON.stringify([jobs87,jobBusy87,jobConfirm87,atBoard,s?.region,s?.x,s?.y,s?.hp,s?.energy,s?.coins]);
 if(sig===jobStamp87)return;
 jobStamp87=sig;const scroll=d.scrollTop, focus=root.contains(document.activeElement)?document.activeElement?.dataset.jobKey:'';
 root.replaceChildren();
 const button=(host,label,key,fn,disabled=false)=>{
   const b=regionButton(host,label,fn,'huntGold');
   b.dataset.jobKey=key;b.disabled=disabled||jobBusy87;return b;
 };
 const go=(host,p,key)=>button(host,'К отметке: '+p[2],key,()=>walkJobs87(p),s?.region!=='cradle');
 info(root,'Заказчик резервирует ремесленные жетоны. Оплата уйдёт мастеру только после доставки.','p');
 info(root,'Баланс: '+jobs87.balance+' жетонов. Срок заказа: 48 часов.','small');
 if(!atBoard)go(root,board,'board');
 else{
   info(root,'Жетоны выдаются за траву, не продаются. Обменов сегодня осталось: '+jobs87.fund_left+'.','small');
   button(root,'Сдать траву за 8 жетонов','fund',()=>jobAct87('fund'),!jobs87.herbs||!jobs87.fund_left);
   const form=info(root,'','form');form.className='jobForm87';
   const field=(title,key,node)=>{
     const l=info(form,title,'label'),el=info(l,'',node);el.dataset.jobKey=key;return el;
   };
   const rec=field('Изделие','recipe','select'),dst=field('Куда доставить','dest','select'),price=field('Оплата жетонами','price','input');
   for(const [k,v] of Object.entries(recipes)){const o=info(rec,v.name,'option');o.value=k}
   for(const [k,v] of Object.entries(places)){const o=info(dst,v[2],'option');o.value=k}
   rec.value=jobDraft87.recipe;dst.value=jobDraft87.dest;
   price.type='number';price.min='5';price.max='200';price.required=true;price.value=jobDraft87.price;
   rec.onchange=()=>{jobDraft87.recipe=rec.value;jobDraft87.nonce=''};
   dst.onchange=()=>{jobDraft87.dest=dst.value;jobDraft87.nonce=''};
   price.oninput=()=>{jobDraft87.price=price.value;jobDraft87.nonce=''};
   const submit=info(form,'Выставить заказ','button');submit.type='submit';submit.disabled=jobBusy87;submit.dataset.jobKey='create';
   form.onsubmit=e=>{
     e.preventDefault();if(!form.reportValidity())return;
     jobDraft87.nonce||=jobKey87();
     jobAct87('create',{recipe:rec.value,dest:dst.value,price:Number(price.value),nonce:jobDraft87.nonce});
   };
 }
 const names={open:'Открыт',taken:'Принят',sealed:'Посылка готова',done:'Доставлен',cancelled:'Отменён'};
 const labels={take:'Взять заказ',craft:'Изготовить',deliver:'Сдать посылку',cancel:'Отменить заказ',release:'Отказаться от заказа'};
 function order(j,host){
   const rec=recipes[j.recipe],p=places[j.dest],wrapper=info(host,'','section');
   wrapper.className='jobRow87';
   info(wrapper,rec.name+' · '+j.price+' жетонов','strong');
   info(wrapper,names[j.status]+(j.late&&['open','taken','sealed'].includes(j.status)?' · срок истёк':'')+' · '+p[2],'small');
   info(wrapper,'Заказчик: '+j.buyer+(j.maker?' · Мастер: '+j.maker:''),'small');
   if(['open','taken'].includes(j.status))info(wrapper,Object.entries(rec.materials).map(([m,n])=>m+' ×'+n).join(' · '),'small');
   for(const op of j.ops){
     const key=j.id+op, args={id:j.id,rev:j.rev};
     if((op==='take'||op==='craft')&&!atBoard){go(wrapper,board,key);continue}
     if(op==='deliver'&&!jobNear87(p)){go(wrapper,p,key);continue}
     if(op==='cancel'||op==='release'){
       if(jobConfirm87===key){
         info(wrapper,op==='cancel'?'Резерв вернётся заказчику.':'Готовое изделие вернётся мастеру; заказ снова появится на доске.','small');
         button(wrapper,'Подтвердить',key,()=>jobAct87(op,args));
         button(wrapper,'Назад',key+'back',()=>{jobConfirm87='';renderJobs87()});
       }else button(wrapper,labels[op],key,()=>{jobConfirm87=key;renderJobs87()});
     }else button(wrapper,labels[op],key,()=>jobAct87(op,args),op==='craft'&&!rec.ready);
   }
 }
 info(root,'Мои заказы','h3');if(!mine.length)info(root,'Пока нет заказов.','p');
 for(const j of mine)order(j,root);
 info(root,'Свободные заказы','h3');if(!available.length)info(root,'Пока свободных заказов нет.','p');
 for(const j of available)order(j,root);
 info(root,'Полученные расходники','h3');
 for(const [k,r] of Object.entries(recipes)){
   info(root,r.name+' ×'+r.owned+' · '+r.detail,'p');
   if(r.owned)button(root,'Использовать: '+r.name,'use-'+k,()=>jobAct87('use',{recipe:k}),
    k==='salve'?s.hp>=100:s.energy>=100);
 }
 d.scrollTop=scroll;
 if(focus)Array.from(root.querySelectorAll('[data-job-key]')).find(el=>!el.disabled&&el.dataset.jobKey===focus)?.focus({preventScroll:true});
}
