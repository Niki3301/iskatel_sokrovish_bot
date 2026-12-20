let talkKey='',lineNo=0,preview=false,spoken='',lastVictory=0,streakTimer;
function portrait(index){
 if(index>=5)return tile(index-5);
 const el=document.createElement('span');
 el.className='portrait';
 el.style.backgroundPosition=(index%3*50)+'% '+(index>=3?100:0)+'%';
 return el;
}
function moonPortrait(){
 const el=document.createElement('span');el.className='portrait';el.style.backgroundPosition='100% 100%';return el;
}
const liskaVoice = {watch:'watch.wav',warn:'warn.wav',warm:'warm.wav'};
let liskaVoiceSeq=0,liskaVoiceTimer,dialogueRenderKey='';
function resetDialogueVoice(){
 ++liskaVoiceSeq;
 clearTimeout(liskaVoiceTimer);
 $('dialogue').dataset.speaking='false';
 if(typeof stopVoiceClip==='function')stopVoiceClip();
}
function liskaExpression(text,state){
 if(state.quest==='steal'||/тень|тени|угол|не стой|дымом|похоронил|хоронила|дышать|забрал искру/i.test(text))return 'warn';
 if(/спасибо|впору|спит|добрался|добралась|рада/i.test(text))return 'warm';
 return 'watch';
}
async function say(index){
 spokenAt53=performance.now();
 if(!soundOn||paused||!audio||$('play').hidden||(typeof voiceLevel150==='function'&&voiceLevel150()===0))return;
 if(index===0&&typeof playVoiceClip==='function'){
   const el=$('dialogue'),id=++liskaVoiceSeq;
   clearTimeout(liskaVoiceTimer);
   el.dataset.speaking='false';
   const face=el.dataset.liskaFace||'watch';
   const ok=await playVoiceClip('ember/liska-voice/'+liskaVoice[face],.82);
   if(ok&&id===liskaVoiceSeq&&!el.hidden){
     el.dataset.speaking='true';
     liskaVoiceTimer=setTimeout(()=>{if(id===liskaVoiceSeq)el.dataset.speaking='false'},1080);
   }
   return;
 }
 const voice=cast[index];
 voice.notes.forEach((v,i)=>{
  const f=v*voice.hz*(1+lineNo*.05);
  tone(f,f*(i%2?.88:1.13),.125,.079,'triangle',i*.086);
  tone(f*1.98,f*2.15,.095,.017,'sine',i*.086);
 });
}
function dialogue(){
 const i=cast.findIndex(n=>s.region===n.zone&&Math.abs(n.x-s.x)+Math.abs(n.y-s.y)<=1);
 const el=$('dialogue');
 if(i<0||!s.hp||s.embers.lane!==null){
   if(!el.hidden)resetDialogueVoice();
   el.hidden=true;talkKey='';spoken='';dialogueRenderKey='';return;
 }
 const person=cast[i],sequel=s.witness?.sequel;
 const lines=person.lines(s);
 if(i===0&&sequel?.step===3)lines.unshift([
   sequel.branch==='share'?'Фонарь всё ещё горит. Сегодня у брода ночует целый караван.':
   'Кто-то просил показать твою метку. Я сказала, что это не моя история.', 'Что ещё?'
 ]);
 const standing=s.renown[s.region]||0;
 if(standing<=-3)lines.push(['У костра шепчутся о твоих проделках. За тропой следи вдвое внимательнее. Звери чуют вражду.','Я всё понял']);
 if(standing>=3)lines.push(['Ты своих в беде не бросаешь. За охоту на здешнюю стаю жители доплатят ещё три монеты.','Спасибо']);
 if(s.mercy_marks&&i===0)lines.push(['Видела следы у воды. Тот зверь, которого ты отпустил, добрался до ручья.','Рад слышать']);
 const key=i+lines[0][0];
 if(key!==talkKey||lineNo>=lines.length){lineNo=0;talkKey=key}
 const [text,reply]=lines[lineNo];
 const speechKey=key+lineNo;
 if(speechKey!==spoken)resetDialogueVoice();
 el.hidden=false;
 const visibleKey=JSON.stringify([i,text,reply,Boolean(soundOn)]);
 if(visibleKey===dialogueRenderKey)return;
 dialogueRenderKey=visibleKey;
 const body=document.createElement('div'),name=document.createElement('strong'),message=document.createElement('p');
 name.textContent=person.name;message.textContent=text;
 body.append(name,message);
 const next=document.createElement('button');
 next.textContent=reply||'Сначала';
 next.onclick=()=>{lineNo=(lineNo+1)%lines.length;dialogue()};
 body.append(next);
 const replay=document.createElement('button');
 replay.innerHTML=glyph(soundOn?'on':'off');
 replay.setAttribute('aria-label','Прослушать реплику');
 replay.onclick=async()=>{
   if(!soundOn){
     if(typeof enableSound==='function')await enableSound();
     else{await $('sound').onclick();return;}
   }
   if(!el.hidden&&spoken===speechKey)say(i);
 };
 const face=portrait(i);
 if(i===2&&characterPack.hasMotion('mars',1,'talk')){
   const frame=reply&&lineNo===0?2:lineNo===1?1:0;
   face.style.backgroundImage='url(ember/fox-and-ember/mars-portrait160.webp)';
   face.style.backgroundSize='300% 100%';
   face.style.backgroundPosition=frame*50+'% 0';
 }

 if(i===0){
   const mood=liskaExpression(text,s);
   el.dataset.liskaFace=mood;face.classList.add('liska-expression');face.dataset.face=mood;
 }
 el.replaceChildren(face,body,replay);
 el.dataset.actor=i;
 if(spoken!==speechKey){spokenAt53=performance.now();spoken=speechKey;say(i)}
}
function scarf(color,trim){
 g.save();g.fillStyle=color;
 g.beginPath();g.moveTo(-2,-21);g.lineTo(-21,-24+Math.sin(clock/210)*2);g.lineTo(-15,-18);g.lineTo(-21,-14);g.lineTo(0,-16);g.fill();
 g.lineCap='round';g.strokeStyle=color;g.lineWidth=5;
 g.beginPath();g.moveTo(-2,-18);g.quadraticCurveTo(4,-10,14,-14);g.stroke();
 ellipse(6,-14,2.4,2.4,trim);ellipse(6,-14,1.3,1.3,'#ecffff');
 g.restore();
}
function actorDetails(kind){
 if(kind==='player'){
  if(wearsNight()){
    scarf(nightSkin.cloth,nightSkin.edge);
    ellipse(10,-30,3,3,nightSkin.edge);ellipse(11,-31,2.6,2.6,nightSkin.fur);
  }else if(s.embers.won)scarf('#b93b2a','#ffdf81');
  return;
 }
 if(kind.startsWith('guest')){
  const id=Number(kind.slice(5));
  scarf(['#9b4865','#386a51','#3b659e','#80629e','#9a632e'][id%5],'#ffd47d');
  if(id%2)ellipse(10,-34,11,3,'#ba8542');
  else for(const x of [5,15]){g.strokeStyle='#efda97';g.lineWidth=.9;g.beginPath();g.arc(x,-23,4,0,7);g.stroke()}
  return;
 }
 if(kind==='smith'){
  scarf('#73442d','#cf9551');
  for(const x of [5,15]){ellipse(x,-31,5,4,'#bf8846');ellipse(x,-31,3,2.4,'#233342')}
  return;
 }
 if(kind!=='npc'&&kind!=='sage')return;
 if(kind==='sage'){
  scarf('#286247','#c0ee8c');
  for(const x of [5,15]){g.strokeStyle='#ffcb70';g.lineWidth=1;g.beginPath();g.arc(x,-23,4,0,7);g.stroke()}
 }else if(s.region==='cradle'){
  scarf('#267058','#ffe494');ellipse(9,-18,5,2.7,'#f9dbac');ellipse(12,-19,1.8,1.2,'#492e26');
 }else if(s.region==='city'&&kind==='npc'){
  scarf('#872a42','#f6c971');ellipse(9,-34,11,3,'#762536');ellipse(9,-37,8,4,'#a6444e');
 }else if(s.region==='exile')scarf('#68569f','#dde2ff');
}
function streakNotice(text){
 const note=$('bonus');note.hidden=false;note.textContent=text;
 clearTimeout(streakTimer);streakTimer=setTimeout(()=>{note.hidden=true},1650);
}
function onResult(a,old,v){
 spell60(a,old,v);
 if(['rescue','guide','satchel','scent'].includes(a.kind)){
   streakNotice(({rescue:'Дымок теперь с тобой',scent:'След ведёт к кабану',guide:'Сумка найдена!',satchel:'Лиска вернула тебе старый плащ'})[a.kind]);
   [330,392,494].forEach((f,i)=>tone(f,f*1.1,.19,.075,'sine',i*.09));
 }
 const enemy=a.target||'wolf';
 if(a.kind==='attack'){
   const combo=old.streak===2&&old.last_foe===enemy&&v.hp>0;
   if(!v[enemy]&&old[enemy]){
     const item=v.loot.length>old.loot.length?v.loot.at(-1):null;
     streakNotice('Победа!  +'+(v.xp-old.xp)+' опыта'+(item?' · '+item.name:''));
     [440,554,659].forEach((f,i)=>tone(f,f*1.03,.22,.09,'triangle',i*.09));
   }else if(combo){
     streakNotice('Серия ×3 · восстановление');
     tone(370,790,.28,.08);
   }
 }
 if(a.kind==='ember_hit'){
  tone(400+v.embers.chain*50,950,.16,.09,'triangle');
  if(v.embers.lane===null){
   lastVictory=Date.now();
   [523,659,784,1046].forEach((f,i)=>tone(f,f*1.02,.35,.09,'sine',i*.08));
   streakNotice(old.embers.won?'Лучшая серия ×'+v.embers.best:'Костёр спасён! +12 монет · +15 опыта');
  }
 }
}
function setupEpisode(){
 $('wardrobe').prepend(moonPortrait());
 $('trySkin').onclick=skinPreview;
 $('outfit').onclick=skinPreview;
 $('emberStart').onclick=()=>act({kind:'ember_start'});
 $('emberStop').onclick=()=>act({kind:'ember_stop'});
 const art='<svg viewBox="0 0 100 100" aria-hidden="true"><path fill="#34204b" stroke="#be93ff" stroke-width="3" d="M12 82Q25 70 18 42L7 12L37 29Q50 22 63 29L93 12L82 42Q75 70 88 82Q68 74 61 88L50 81L38 89Q29 76 12 82Z"/><path fill="#ffcc63" d="M25 42Q31 65 45 52Z M75 42Q69 65 55 52Z"/><path fill="#ff8053" d="M50 54Q31 69 50 76Q69 69 50 54"/></svg>';
 for(let n=0;n<6;n++){
  const b=document.createElement('button');
  b.innerHTML=art;b.setAttribute('aria-label','Тень '+(n+1));
  b.onclick=()=>{
   const e=s.embers;
   if(busy||e.lane!==n)return;
   act({kind:'ember_hit',lane:n,run:e.run,step:e.step});
  };
  $('lanes').append(b);
 }
}
function episode(){
 moonPanel();
 const e=s.embers,active=e.lane!==null,atCamp=s.region==='cradle'&&Math.abs(s.x)+Math.abs(s.y)<=1&&s.hp>0;
 $('play').classList.toggle('defending',active);
 $('scene').classList.toggle('defending',active);
 $('battle').hidden=!active;
 $('emberStart').hidden=!atCamp||active;
 $('emberStart').classList.toggle('replay',e.won);
 $('emberStart').title=e.won?'Рекорд '+e.best+'/8':'+12 монет';
 $('emberStart').textContent=e.won?'Защита костра':'Спасти костёр';
 $('defense').hidden=!active;
 if(active){
  $('count').textContent=e.step+'/8  ·  Серия ×'+e.chain;
  $('sparks').value=e.step;
  [...$('lanes').children].forEach((b,n)=>{b.disabled=n!==e.lane});
 }
 dialogue();
 const combo=$('combo');
 combo.hidden=!s.streak||active;
 if(!combo.hidden)combo.textContent='Серия '+s.streak+'/3 · третий удар вернёт до 4 здоровья и 8 энергии';
 if(wearsNight()){
  $('avatar').replaceChildren(moonPortrait());$('avatar').dataset.key='preview';
 }
 if(active||Date.now()-lastVictory<1200)document.querySelector('aside').scrollTop=0;
}
