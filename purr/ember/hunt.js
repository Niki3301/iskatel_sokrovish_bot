// All rewards and targets are resolved by the server. Auto only acts on shades.
let huntAuto=false,preparing=false,beatDue=0,petJoy=0;
function huntPanel(){
 rangeHUD();
 const h=s.hunts,button=$('huntOpen');
 button.hidden=!h||practice||s.echo||s.moon||s.embers.lane!==null||s.first_night==='danger';
 const run=h?.run;
 $('homeJournal').hidden=practice||!s.camp;
 if(run?.options?.length&&!document.querySelector('dialog[open]')&&!$('play').hidden)fieldMenu('Охота');
 $('play').classList.toggle('hunting',!!run);
 $('huntStrip').hidden=!run;
 if(!h||practice||!s.honors)return;
 const i=h.chapter,ch=s.honors.chapters[i];
 const ready=ch&&h.stats[ch[2]]>=ch[3]||s.honors.medals.some(([key,n],idx)=>h.stats[key]>=n&&!h.medals.includes(idx));
 button.classList.toggle('earned',!!ready||!!s.watch?.raid);
 $('huntName').textContent=run?run.wave+(run.endless?' ∞':'/3'):'Охота';
 if(run){
   $('huntWave').textContent='Волна '+run.wave+(run.endless?' · ':'/3 · ')+'Враги '+s.pack.filter(m=>m.hp).length+(run.crystal?' · '+elements[run.crystal.element]+' '+run.crystal.hits+'/3':'');
   $('huntMode').setAttribute('aria-pressed',String(huntAuto));
   $('huntMode').textContent=huntAuto?'Авто ✓':'Вручную';
 }
}
function huntFeedback(a,old,v){
 watchFeedback(old,v);
 const prior=old.hunts?.run,next=v.hunts?.run;
 if(v.daily.resolve>old.daily.resolve||v.hunts?.stats.shades>(old.hunts?.stats.shades||0))petJoy=performance.now()+890;
 if(['hunt_reward','deed','order'].includes(a.kind)){
   sample('loot');petJoy=performance.now()+1000;
   if($('huntBook').open)drawHuntBook(v);
 }
 if(prior&&!next){
   huntAuto=false;
   streakNotice(v.hunts.report);
   if(v.hunts.stats.clear>(old.hunts.stats.clear||0))sample('rare_drop');
 }else if(next&&next.wave!==prior?.wave){
   streakNotice(next.endless?(next.wave%10===0?'Вожак разлома!':'Разлом · '+next.wave):next.wave===3?'Вожак вышел на след!':'Прорыв · волна '+next.wave+'/3');
   tone(285,660,.25,.06);beatDue=performance.now()+950;
 }
}
function drawHuntBook(v=s){
 const h=v.hunts,{medals,chapters,story}=v.honors;
 const body=$('huntBody');body.replaceChildren();
 travelTabs(v);
 if(fieldPage==='Тропы'){journeyBook581(body,v);return}
 if(fieldPage!=='Охота'){paintVillage(body,v);return}
 if(!h.run&&v.watch?.raid)watchMenu(body,v);
 if(v.journey&&!h.run&&v.hp&&v.first_night!=='danger'&&!v.bell.battle){
   const road=regionButton(body,'',()=>openSite581(''),'road581');
   road.append(icon581(goods581,0,64));
   const desc=info(road,'','span');info(desc,'Тропы региона','b');
   info(desc,v.journey.title+(v.journey.places.merchant?' · Караван':' · Странница'),'small');
 }
 const intro=info(body,'','div');intro.className='huntIntro';
 const run=h.run;
 if(run?.options?.length){riftChoice(intro,h);return}
 info(intro,run?'Волна '+run.wave+(run.endless?' · Разлом':' из 3'):'Прорыв · три волны','strong');
 info(intro,run?'Войди под защиту костра или жителей, чтобы отступить.':'Восемь теней. На третьей волне выходит вожак. За все волны +24 опыта и от 8 пыли. Каждая победа в регионе усиливает следующую стаю.','p');
 if(run){
   if(run.crystal)info(intro,'Кристалл · '+elements[run.crystal.element]+' · '+run.crystal.hits+'/3. Удар +1, блок и вихрь +2.','small');
   if(run.endless)info(intro,'Пыль +'+run.total+' · припасы +'+run.supplies+' · '+Object.entries(run.buffs).map(([k,n])=>riftSkills[k][0]+' ×'+n).join(' · '),'small');
   regionButton(intro,'Вернуться в бой',()=>$('huntBook').close());
   regionButton(intro,'Отступить',async()=>{if(await act({kind:'hunt_stop',serial:h.serial}))$('huntBook').close()});
 }else if(!v.hp)info(intro,'Вернись к костру, чтобы ожить.','p');
 else if(v.first_night==='danger'||v.bell.battle)info(intro,'Сначала заверши текущий бой.','p');
 else{
   regionButton(intro,'В бой',()=>launchHunt(false),'huntGold');
   regionButton(intro,'Автобой',()=>launchHunt(true));
   info(intro,'Из укрытия кот сам выйдет на тропу. Авто действует только против теней.','small');
 }
 if(!run&&v.hp&&v.first_night!=='danger'&&!v.bell.battle){
   const r=info(body,'','section');r.className='rift';
   info(r,'Бесконечный разлом · рекорд '+(h.stats.record||0),'strong');
   info(r,'Каждая десятая волна даёт босса, снаряжение и эссенцию. Дары действуют до выхода. Добыча остаётся.','p');
   info(r,'Разбей кристалл тремя попаданиями. Огонь обжигает ближних, лёд оглушает, гроза бьёт вдаль и возвращает энергию. Без зачарования стихии сменяются по волнам.','small');
   regionButton(r,'В разлом',()=>launchHunt(false,'rift'),'huntGold');
   regionButton(r,'Авто ∞',()=>launchHunt(true,'rift'));
 }
 if(!v.camp?.bonded)info(intro,'За две тени откроется шмель Пушок в разделе «Спутники».','small');
 if(!run&&v.honors.camps)rangeBook(body,v);
 if(!run&&v.frontier)regionButton(intro,'Прошлая жизнь · '+v.frontier.lines.length+'/4',()=>fieldMenu('Отголоски'),'postLink');
 if(!run&&v.camp?.mail&&v.village.choices[v.region]!==undefined){
   const m=v.camp.mail;
   regionButton(intro,'Лунная почта · '+(m.stage==='carry'?'К костру':m.stage==='trail'?'Новое письмо':m.finished+'/12'),()=>fieldMenu('Письмо'),'postLink');
 }
 if(h.report&&!run)info(intro,h.report,'small');
 info(body,'Колокольчик · '+h.chapter+'/'+chapters.length,'h3');
 const ch=chapters[h.chapter];
 function reward(box,book,index,key,n){
   const count=Math.min(n,h.stats[key]||0);
   const p=info(box,'','progress');p.max=n;p.value=count;
   info(box,count+' / '+n,'small');
   if(count===n)regionButton(box,book==='chapter'?'Забрать 15 монет':'+8 пыли',()=>act({kind:'hunt_reward',book,index}),'huntGold');
 }
 if(ch){
   const card=info(body,'','section');info(card,ch[0],'strong');info(card,ch[1],'p');
   reward(card,'chapter',h.chapter,ch[2],ch[3]);
 }
 if(story.length){
   const notes=info(body,'','details');info(notes,'Воспоминания · '+story.length,'summary');
   for(const line of story)info(notes,line,'p');
   info(body,story.at(-1),'blockquote');
 }
 info(body,'Достижения · '+(h.medals.length+Object.values(h.ranks||{}).reduce((a,b)=>a+b,0))+'/154','h3');
 drawRanks(body,v);
 const grid=info(body,'','div');grid.className='medals';
 const captions={chain:'Попадания с перерывами до 8 с',record:'Пройти волн подряд',riftboss:'Победить вожаков разлома',clear:'Пройти прорывы',shades:'Развеять тени',block:'Блокировать',dodge:'Увернуться',combo:'Завершить серии ×3',multihit:'Вихрь по группе',clean:'Победить без ран',spare:'Пощадить зверей',zones:'Прорывы в разных землях',elite:'Одолеть вожаков',perfect:'Победить с 20 HP или меньше'};
 const priority=([key,n],i)=>h.medals.includes(i)?2:(h.stats[key]||0)>=n?0:1;
 medals.forEach(([key,n,label],i)=>{
   const card=info(grid,'','section');card.style.order=priority(medals[i],i);
   info(card,label,'strong');info(card,captions[key],'p');
   if(h.medals.includes(i))info(card,'Получено ✓','small');
   else reward(card,'medals',i,key,n);
 });
}
async function launchHunt(auto,mode='short'){
 if(preparing||busy||walk||!s.hp)return;
 preparing=true;
 try{
   $('huntBook').close();tab('play');releaseKeys();target=null;
   if(packSafe(s)){
     const q=[[s.x,s.y]],seen=new Set();
     for(const [x,y] of q){
       if(!packSafe({...s,x,y})){target={x,y};break}
       for(const [a,b] of [[x-1,y],[x,y-1],[x+1,y],[x,y+1]]){
         const id=a+','+b;
         if(Math.max(Math.abs(a),Math.abs(b))>mapEdge()||seen.has(id)||solid(s.region,a,b))continue;
         seen.add(id);q.push([a,b]);
       }
     }
     if(!target){streakNotice('Выйди из укрытия');return}
     const path=target;
     while(target===path||walk||busy){
       if(paused||$('play').hidden||document.querySelector('dialog[open]')||target&&target!==path)return;
       await new Promise(resolve=>setTimeout(resolve,70));
     }
     if(s.x!==path.x||s.y!==path.y)return;
   }
   huntAuto=auto;
   if(!await act({kind:'hunt_start',mode,serial:s.hunts.serial})){
     huntAuto=false;streakNotice('Передохни несколько секунд и начни снова');
   }
 }finally{preparing=false}
}
function setupHunt(){
 $('huntOpen').onclick=$('huntJournal').onclick=()=>{
   if(!s?.honors||practice)return;
   fieldMenu('Охота');
 };
 $('homeJournal').onclick=()=>fieldMenu('Дом');
 $('huntClose').onclick=()=>$('huntBook').close();
 $('huntMode').onclick=()=>{huntAuto=!huntAuto;huntPanel()};
}
setInterval(()=>{
 if(!started||!s?.hunts?.run||!s.hp||busy||walk||paused||target||document.hidden||$('play').hidden||document.querySelector('dialog[open]'))return;
 if(s.hunts.run.options?.length){fieldMenu('Охота');return}
 const now=performance.now();
 if(now>=beatDue){beatDue=now+900;packClock();return}
 if(!huntAuto||now<combatReady)return;
 const close=s.pack.filter(p=>p.hp&&p.shade&&distanceTo(p)<=1);
 const m=close.find(p=>p.mode==='warn'&&p.elite)||close.find(p=>p.mode==='warn')||close.sort((a,b)=>a.hp-b.hp)[0];
 if(!m)return;
 if(m.mode==='warn'&&m.elite&&m.pattern!=='ram'&&s.energy>=9){wildAction(m,'dodge');return}
 if(m.mode==='warn'&&m.pattern==='ram'&&s.energy>=5)wildAction(m,'block');
 else if(now>=sweepReady&&s.energy>=18&&s.pack.filter(p=>p.hp&&distanceTo(p)<=2).length>=2)wildAction(m,'sweep');
 else wildAction(m,'assist');
},125);
