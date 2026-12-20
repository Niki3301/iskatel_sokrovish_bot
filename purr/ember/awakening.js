// The patrol clock is server time. Never use a phone's wall clock to time a parry.
let synced58=0,stamp58=0,hold58=null;
function now58(){
 if(s?.server_now&&stamp58!==s.server_now){stamp58=s.server_now;synced58=performance.now()}
 return stamp58?stamp58+(performance.now()-synced58)/1000:Date.now()/1000;
}
const wildlife58=[
 ['Моховой волк','Зовёт стаю и заходит с фланга',1.14,155],
 ['Бронекабан','Разгоняется по прямой. Сойди с линии',1.16,195],
 ['Аметистовый паук','Паутина повышает цену уворота до 15',.99,124],
 ['Изумрудная кобра','Ждёт в засаде. Яд снимает по 2 HP за ход',1,205],
 ['Бурый страж','Охраняет логово. Тяжёлый удар наносит +5',1.3,218],
 ['Дух метели','Исчезает и прыгает за спину',1.12,147],
 ['Енот-разбойник','Поджидает в укрытии и зовёт подмогу',1.03,138],
 ['Седой командир','Воем собирает стаю',1.26,158],
 ['Огненный тритон','Обжигает на 4 дополнительных HP',.98,115],
 ['Лунный ушан','При попадании отнимает 7 энергии',.87,110],
 ['Снежный барс','Пробивает половину брони',1.17,142],
 ['Ворон дозора','Поднимает тревогу и созывает зверей',.93,130]
];
const patterns58={web:'Паутина · блокируй',venom:'Ядовитый укус',phase:'Из тумана',ambush:'Засада',alarm:'Зов стаи',drain:'Кража энергии',burn:'Ожог',crush:'Тяжёлый удар'};
const colors58={ram:'#ff773a',web:'#cc95ff',venom:'#a5e856',howl:'#ffcd50',alarm:'#ffcd50',phase:'#87defc',drain:'#c886ef',burn:'#ff632c'};
function guide58(card){
 const book=info(card,'','details');book.className='field58';
 info(book,'Звери патруля · 12 видов','summary');
 book.ontoggle=()=>{
   if(!book.open||book.children.length>1)return;
   wildlife58.forEach(([name,tip],i)=>{
     const row=info(book,'','div'),portrait=info(row,'','i');
     portrait.style.backgroundImage='url(ember/fauna'+(i>>2)+'.webp)';
     portrait.style.backgroundPosition='0 '+(i%4*100/3)+'%';
     const desc=info(row,'','span');info(desc,name,'b');info(desc,tip,'small');
   });
 };
}
function concealed58(m){
 return !m.opener&&!s.watch?.raid?.ids.includes(m.id)&&distanceTo(m)>2&&
  (m.mode==='mist'||([3,6].includes(m.breed)&&!m.revealed&&!m.elite));
}
function tell65(m){
 const row={
   ram:['Таран','уйди с линии'],rip:['Выпад','увернись'],phase:['Прыжок из тумана','увернись'],
   venom:['Ядовитый укус','увернись'],web:['Паутина','поставь блок'],crush:['Тяжёлый удар','поставь блок'],
   drain:['Кража энергии','поставь блок'],burn:['Огненный плевок','поставь блок'],
   howl:['Вой стаи','сбей ударом'],alarm:['Тревога','сбей ударом'],ambush:['Выпад из засады','увернись']
 }[m.pattern];
 return row?row.join(' · '):'Готовит удар';
}
const instinctHints65={
 'Ярость хищника':'Заряженный удар сразу разгоняет серию',
 'Зов зверя':'Заряженный удар сразу разгоняет серию',
 'Стойка стража':'Удачный блок возвращает энергию',
 'Второе дыхание':'Удачный блок возвращает энергию',
 'Тихий шаг':'Удачный уворот даёт больше времени на контрудар',
 'Эхо двойника':'Удачный уворот даёт больше времени на контрудар'
};
function warning58(m,x,y,px,py){
 const color=colors58[m.pattern]||'#ff765d';
 g.save();g.strokeStyle=color;g.lineWidth=1.6;
 const response=m.tell?.counter;
 const now=now58(),fake=(m.tell?.fake||0)>now;
 const width=response==='dodge'||m.pattern==='ram'?12:7,angle=Math.atan2(py-y,px-x);
 if(fake)g.setLineDash([4,3]);
 const u=width*Math.sin(angle),v=-width*Math.cos(angle)*.64;
 g.fillStyle=color+'38';g.beginPath();
 if(response==='interrupt'){
   const r=31+Math.max(0,Math.min(m.tell.duration,m.tell.duration-(m.strike-now)))*6;
   g.ellipse(x,y,r,r*.49,0,0,7);
 }else if(response==='block'){
   g.moveTo(px,py-17);g.lineTo(px+23,py-3);g.lineTo(px,py+13);g.lineTo(px-23,py-3);g.closePath();
 }else{
   g.moveTo(x-u,y-v);g.lineTo(x+u,y+v);g.lineTo(px+u,py+v);g.lineTo(px-u,py-v);g.closePath();
 }
 g.fill();g.stroke();
 g.beginPath();g.ellipse(px,py,27,13,0,0,7);g.stroke();
 g.setLineDash([]);
 const remaining=m.strike-now;
 g.lineWidth=3;g.strokeStyle=remaining<=.42?'#92ffe0':color;
 g.beginPath();g.ellipse(x,y,25,11,0,-Math.PI/2,Math.PI*(2*Math.max(0,Math.min(1,remaining/(m.tell?.duration||1.65)))-.5));g.stroke();
 g.restore();
}
function pose58(m,phase,wave,rush){
 if(!m.hp||m.mode==='stun')return 2;
 if(wave)return rush?3:2;
 if(m.mode==='warn')return m.strike-now58()<.24?3:2;
 if(m.mode==='hunt'||m.mode==='siege')return 3;
 if(m.mode==='mist'||m.mode==='hide')return 2;
 if(phase>=1||reduced)return 0;
 const sprint=['chase','flee','rush','stalk'].includes(m.mode);
 const steps=sprint?[2,1,1,0,2,1,1,0]:[0,1,0,2];
 return steps[Math.floor(phase*steps.length)];
}
let boarSprite110=null,boarSpriteTried110=false;
function boarFrame110(mode,phase,wave,rush,still){
 if(wave&&rush)return still?4:5;
 if(mode==='warn')return 4;
 if(still||phase>=1||phase<0)return 0;
 return [1,2,3,2][Math.min(3,Math.floor(phase*4))];
}
function paintedBoar110(m,size,t,wave,rush){
 if(m.breed!==1||m.shade||m.elite||m.opener||m.mode==='stun'||!m.hp||m.nocturnal)return false;
 if(!boarSpriteTried110){
   boarSpriteTried110=true;
   const candidate=new Image();
   candidate.onload=()=>{if(candidate.naturalWidth===960&&candidate.naturalHeight===136){boarSprite110=candidate;dirty=true}};
   candidate.src='ember/boar110.webp';
 }
 if(!boarSprite110)return false;
 const f=boarFrame110(m.mode,t,wave,rush,reduced),w=Math.min(size*1.08,69),h=w*136/160;
 g.save();g.imageSmoothingEnabled=true;
 g.drawImage(boarSprite110,f*160,0,160,136,-w/2,-h*126/136,w,h);
 g.restore();return true;
}
function animal58(m,size,t,wave,rush,strength=1){
 if(classicArt||m.breed==null||m.shade)return false;
 if(paintedBoar110(m,size,t,wave,rush))return true;
 const b=m.opener?7:m.breed,frame=pose58(m,t,wave,rush);
 const img=sheet('fauna'+(b>>2));if(!img)return false;
 const w=size*wildlife58[b][2],flying=b===9||b===11||b===5;
 const rhythm=clock/wildlife58[b][3]+m.slot,limp=m.hp*4<=m.max;
 const idle=!frame&&t>=1&&m.hp&&!reduced;
 g.save();
 if(flying&&m.hp)g.translate(0,-8-(reduced?0:Math.sin(rhythm*.68)*3));
 if(!reduced&&t<1&&limp){g.rotate(.15*Math.max(0,Math.sin(t*12))*strength);g.translate(0,3*strength)}
 if(m.mode==='mist'||m.mode==='phase')g.globalAlpha*=.54;
 if(wave&&!rush&&!reduced){g.translate(6*wave,-3*wave);g.rotate(-.16*wave)}
 if(m.nocturnal){
   g.shadowColor='#7797ff';g.shadowBlur=6;
   if(quality!=='low')g.filter='hue-rotate(52deg) saturate(1.45)';
 }
 if(m.elite&&quality!=='low'){g.shadowColor='#ffbf5b';g.shadowBlur=7}
 if(quality==='high'&&m.name?.includes('Ночь · '))g.filter='hue-rotate(26deg) brightness(1.09)';
 g.translate(-w/2,-.89*w);g.scale(w/200,w/200);
 const sx=200*frame,sy=200*(b%4);
 const part=(x,y,width,height)=>g.drawImage(img,sx+x,sy+y,width,height,x,y,width,height);
 // Pivot only free ear tips and tails. The paws remain on their ground anchor.
 if(idle&&quality!=='low'&&[0,5,7,10].includes(b)){
   const ear=b===0?37:30,cut=b===0?62:55;
   part(0,0,ear,200);part(ear,cut,78-ear,200-cut);part(78,0,75,200);
   g.save();g.translate(ear+18,cut);g.rotate(.14*Math.pow(Math.max(0,Math.cos(rhythm*.79)),14));
   g.translate(-ear-18,-cut);part(ear,0,78-ear,cut+1);g.restore();
   g.save();g.translate(153,108);g.rotate(.05*Math.sin(rhythm*.5));g.translate(-153,-108);
   part(152,0,48,200);g.restore();
 }else part(0,0,200,200);
 if(m.mode==='stun'&&m.hp){
   for(let j=0;j<3;j++){
     const a=j*2.094+(reduced?0:clock/133);
     ellipse(95+36*Math.cos(a),18+9*Math.sin(a),6,5,'#ffde6e');
   }
 }
 g.restore();return true;
}
function finishing58(m){return !practice&&m&&!m.opener&&!m.shade&&m.hp>0&&m.hp*4<=m.max}
function combatClock58(){
 if(!s||$('combatPad').hidden||practice)return;
 const m=nearestWild();if(!m)return;
 const time=now58(),btn=$('combat_strike'),pad=$('combatPad');
 const counter=s.counter?.foe===m.id&&time<s.counter.until;
 const held=hold58?.ready?performance.now()-hold58.ready:0;
 const charge=held>=510&&held<4400;
 btn.classList.toggle('charging58',!!hold58?.job);
 const text=held>=4400?'Удар':charge?'Отпусти':hold58?.job?'Заряд':finishing58(m)?'Добить':counter?'Ответ':'Удар';
 if(btn.lastChild.textContent!==text)btn.lastChild.textContent=text;
 btn.classList.toggle('primed58',!!charge||!!counter);
 const warning=m.mode==='warn',delta=m.strike-time;
 pad.classList.toggle('perfect58',warning&&delta<=.42&&delta>=-.12);
 const web=s.web_until>time;
 $('combat_dodge').disabled=!warning||s.energy<(web?15:9);
 const meter=$('timing58');
 meter.hidden=!warning;meter.style.setProperty('--time',Math.max(0,Math.min(1,delta/(m.tell?.duration||1.65)))*100+'%');
 const statuses=[];
 if(warning&&m.tell?.fake)statuses.push(m.tell.fake>time?'Обманный замах · жди':'Теперь выпад · уворот');
 if(warning&&m.tell?.counter==='interrupt'&&delta<=.4)statuses.push('Вой поздно сбивать · защищайся');
 if(s.slow_until>time)statuses.push('Замедление');
 if(s.venom?.expires>time&&s.venom.ticks)statuses.push('Яд ×'+s.venom.ticks);
 if(web)statuses.push('Паутина · 15');
 if(s.flurry?.foe===m.id&&time-s.flurry.at<2.4)statuses.push('Серия '+s.flurry.count+'/5');
 if(m.broken>time)statuses.push('Пробой');
 const label=statuses.join(' · '),out=$('state58');
 if(out.textContent!==label)out.textContent=label;
}
function bind58(){
 const btn=$('combat_strike'),pad=$('combatPad'),layout=$('layout58');
 info(pad,'','small').id='state58';info(pad,'','i').id='timing58';
 try{layout.value=localStorage.getItem('purr.layout58')||'normal'}catch{}
 layout.onchange=()=>{
   pad.dataset.layout=layout.value;
   try{localStorage.setItem('purr.layout58',layout.value)}catch{}
 };
 layout.onchange();
 let suppress=0;
 btn.onclick=e=>{
   if(e.detail&&performance.now()<suppress)return;
   const m=nearestWild();wildAction(m,finishing58(m)?'finish':'strike');
 };
 btn.oncontextmenu=e=>e.preventDefault();
 btn.onpointerdown=e=>{
   const m=nearestWild();
   if(e.isPrimary)suppress=0;
   if(!e.isPrimary||e.button!==0||!m||practice||hold58||s.energy<14||finishing58(m)||performance.now()<combatReady)return;
   btn.setPointerCapture(e.pointerId);
   const h=hold58={id:e.pointerId,foe:m.id,turn:m.turn};
   h.timer=setTimeout(()=>{
     if(busy&&!pulseJob||hold58!==h||m.id!==nearestWild()?.id)return;
     h.job=act({kind:'wild_windup',foe:h.foe,turn:h.turn}).then(ok=>{
       if(ok)h.ready=performance.now();
       return ok;
     });
   },150);
 };
 function release(e,cancel){
   const h=hold58;if(!h||e&&h.id!==e.pointerId)return;
   clearTimeout(h.timer);hold58=null;
   if(cancel)return;
   suppress=performance.now()+360;
   const charged=h.ready&&performance.now()-h.ready>=510&&performance.now()-h.ready<4400;
   const fire=()=>{
     const m=nearestWild();
     if(!paused&&!document.hidden&&m?.id===h.foe&&m.turn===h.turn&& !$('combatPad').hidden)
       wildAction(m,charged?'charge':'strike');
   };
   if(h.job)h.job.then(fire);else fire();
 }
 btn.onpointerup=e=>release(e,false);
 btn.onlostpointercapture=btn.onpointercancel=e=>release(e,true);
 addEventListener('blur',()=>release(null,true));
 document.addEventListener('visibilitychange',()=>{if(document.hidden)release(null,true)});
 setInterval(()=>{if(started&&!document.hidden&&!paused)combatClock58()},65);
}

// Draw the hero's timing cues in world coordinates, independent of the HUD.
function combatFX58(){
 const age=impact?clock-impact.at:10000;
 if(s.instinct?.left&&s.instinct.until>now58()){
   const aura=s.instinct.aura,t=reduced?0:clock*.005;
   g.save();g.strokeStyle=aura;g.lineWidth=2;
   g.beginPath();g.ellipse(0,0,29,11,0,0,Math.PI*2);g.stroke();
   if(!reduced&&quality!=='low') for(let i=0;i<5;i++)ellipse(Math.sin(i*1.25+t)*28,-(i*9+t*8)%40,2,2,aura);
   g.restore();
 }

 const slow=s?.slow_until?s.slow_until-now58():0;
 if(slow>0||hold58?.job){
   const f=slow>0?Math.min(1,slow*2):hold58.ready?Math.min(1,Math.max(0,(clock-hold58.ready)/510)):0;
   g.save();g.strokeStyle=slow>0?'#99efff':f>=1?'#abffdd':'#ffce68';g.lineWidth=2.5;
   g.globalAlpha=.4+f*.55;
   g.beginPath();g.ellipse(0,0,24+12*f,9+4*f,0,-1.57,-1.57+6.28*f);g.stroke();
   for(let j=0;j<7;j++){
     const a=clock*.004+j*.898;
     ellipse(Math.sin(a)*31,Math.cos(a)*11-40*((clock/720+j/7)%1)*f,1.7,1.7,g.strokeStyle);
   }
   g.restore();
 }
 if(!impact||age<0||age>=460||!(impact.charged||impact.kind==='finish'||impact.counter||impact.combo===5))return;
 const f=age/460;
 g.save();g.globalAlpha=1-f;g.lineCap='round';
 g.strokeStyle=impact.counter?'#86fbea':impact.kind==='finish'?'#ff7146':'#ffe085';
 for(let j=0;j<3;j++){
   g.lineWidth=(1-f)*(5-j);
   g.beginPath();g.ellipse(0,-18,18+f*49+j*5,10+f*25+j*3,-.56+j*.5,5*f+j,5*f+j+2.9);g.stroke();
 }
 g.restore();
}
