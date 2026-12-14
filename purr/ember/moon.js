const moonHeavy=m=>(m.turn+m.pattern+m.wave)%3===2;
const moonGifts={thorn:['Шип','+5 к удару'],spring:['Родник','+22 здоровья'],frost:['Иней','−3 к получаемому урону']};
const moonIntro=[
 'Из пепла выпорхнул ворон. В его клюве блеснула бирка с твоим именем.',
 'В дупле старой ивы кто-то точит когти в такт твоему сердцу.',
 'На дне долины зазвенели колокольчики пропавшего каравана.',
 'В окне напротив твоё отражение движется само по себе.',
 'На остывшем камне проступают следы огненных лап.',
 'Сквозь лёд слышен стук. Кто-то просит разбить озеро.',
 'Под волнами горят сотни свечей. Все они плывут к тебе.',
 'В шахте обвал. За стеной тебя окликают старым именем.',
 'Изгнанники оставили у костра маску с твоими глазами.',
 'Стоило закрыть глаза, как запретная тропа сама нашла тебя.',
 'На троне спит котёнок. Откуда у него твой шрам?',
 'Ты на краю неба. Под лапами мерцает твой первый костёр.'
];
function moonPanel(){
 const d=$('dream'),card=$('moonCard'),start=$('moonStart'),m=s.moon,z=zones.indexOf(s.region);
 const oath=s.moons?.[s.region],free=oath==='free';
 start.onclick=()=>act({kind:'moon_start'});
 start.hidden=!s.hp||!closeTo(0,0)||s.embers.lane!==null;
 start.title=oath?'Повторить сон':'3 волны · +24 опыта';
 start.textContent='Зов Луны';
 if(!m){if(d.open){d.close();dirty=true}return}
 releaseKeys();target=null;
 const send=move=>{if(!paused&&!busy)act({kind:'moon_turn',id:m.id,step:m.step,move})};
 d.oncancel=e=>{e.preventDefault();send('exit')};
 const before=card.dataset.battle===m.id?Number(card.dataset.hp):0;
 card.dataset.battle=m.id;card.dataset.hp=m.hp;
 card.replaceChildren();
 const row=info(card,'','div');row.className='moonTop';
 info(row,'ЗОВ ЛУНЫ  /  '+(m.wave+1)+' ИЗ 3'+(practice?'  ·  ТРЕНИРОВКА':''),'strong');
 regionButton(row,'Выйти',()=>send('exit'));
 const heading=info(card,realm.bosses[m.enemy].name,'h2');heading.id='moonTitle';
 const stage=info(card,'','div');stage.className='moonStage';
 for(const name of ['leftOak','rightOak','kit','spirit']){
   const el=info(stage,'','span');el.className=name;
   if(name==='spirit')el.style.backgroundPosition=(m.enemy%4*100/3)+'% '+Math.floor(m.enemy/4)*100/3+'%';
 }
 if(before>m.hp){
   stage.classList.add('strike');info(stage,'−'+(before-m.hp),'b');
   sample('attack');tone(170,58,.17,.14,'triangle');
 }else if(!m.step||m.phase==='won')sample('portal');
 const bars=info(card,'','div');bars.className='moonBars';
 function bar(text,n,max){
   const box=info(bars,text+'  '+n+' / '+max,'strong'),meter=info(box,'','progress');
   meter.max=max;meter.value=n;
 }
 bar('Ты',m.life,72);bar('Дух',m.hp,32+m.wave*16+2*z);
 const line=info(card,'','p');line.setAttribute('role','status');
 const moves=info(card,'','div');moves.className='moonMoves';
 const option=(id,title,hint)=>{
   const b=regionButton(moves,title,()=>send(id));b.dataset.move=id;
   info(b,hint,'small');return b;
 };
 if(m.phase==='fight'){
   const heavy=moonHeavy(m);
   line.textContent=(m.step===0?moonIntro[z]+' ':'')+(heavy?'Мощный выпад! Парируй, чтобы вернуть 18 урона.':'Быстрый выпад. Ударь, чтобы накопить заряд.')+
    (m.perks.length?'  ·  '+m.perks.map(k=>moonGifts[k][0]).join(' + '):'');
   option('cut','Удар', (m.perks.includes('thorn')?19:14)+' урона · +1');
   option('parry','Парировать',heavy?'Без урона · +2':'Блок · −'+(m.perks.includes('frost')?1:4)+' HP');
   const burst=option('burst','Затмение',m.focus===3?'32 урона · щит':'Заряд '+m.focus+' / 3');
   burst.disabled=m.focus!==3;
   moves.querySelector('[data-move='+(m.focus===3?'burst':heavy?'parry':'cut')+']').className='moonGold';
 }else if(m.phase==='gift'){
   line.textContent='Дух отступил. Выбери дар до конца сна.';
   for(const [id,pair] of Object.entries(moonGifts))if(!m.perks.includes(id))option(id,...pair);
 }else if(m.phase==='oath'&&!oath){
   line.textContent='«Я охранял твоё прошлое. Теперь отпусти меня или забери искру». Выбор навсегда изменит бои с местными зверями.';
   option('free','Отпустить','Блок сильнее на 2 · +2 репутации');
   option('keep','Взять искру','Без блока и уклонения +2 к урону · +2 эссенции');
 }else if(m.phase==='lost'){
   line.textContent='Ты проснулся у огня. Здоровье и вещи целы. Против мощного выпада используй парирование.';
   option('exit','Проснуться','К костру');
 }else if(m.phase==='oath'){
   line.textContent='Дух помнит твой выбор. Повторный сон не меняет награду.';
   option(oath,'Завершить сон',free?'Дух на свободе':'Искра с тобой');
 }else{
   line.textContent=(m.first?'+24 опыта · ':'')+(free?'Дух на свободе. Блок сильнее на 2.':'Искра с тобой. Урон без защиты выше на 2.');
   option('exit','Проснуться',practice?'Тренировка без сохранения':'Открыто снов '+Object.keys(s.moons).length+' / 12');
   if(m.first)[392,494,587,784].forEach((f,i)=>tone(f,f,.36,.08,'sine',.09*i));
 }
 if(!d.open)d.showModal();
 if(!d.contains(document.activeElement)){d.tabIndex=-1;d.focus({preventScroll:true})}
 d.onkeydown=e=>{
   if(e.repeat||e.altKey||e.metaKey||e.ctrlKey)return;
   const i=['Digit1','Digit2','Digit3'].indexOf(e.code);
   if(i>=0&&m.phase==='fight'){e.preventDefault();moves.children[i]?.click()}
 };
}
function moonSync(){
 if(!$('dream').open||$('syncDream'))return;
 const b=regionButton($('moonCard'),'Восстановить связь с миром',()=>location.reload());
 b.id='syncDream';
}
