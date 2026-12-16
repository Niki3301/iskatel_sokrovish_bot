// A local tutorial only. No account data, imports, checkpoints or online rewards.
function startPractice(){
  practice=true;
  s=structuredClone(practiceHero);
  document.body.classList.add('practice');
  const box=document.createElement('details');
  box.id='practice';
  info(box,'Тренировка · без сохранения','summary');
  info(box,'Сервер пока недоступен. Спаси костёр и помоги Лиске справиться с лесными зверями.','p');
  regionButton(box,'Войти в онлайн-мир',()=>location.reload());
  $('play').prepend(box);
  $('save').textContent='Тренировочный персонаж';
  $('msg').textContent='';
  render();started=true;
  refreshStore();
  ysdk?.features?.LoadingAPI?.ready();
  pauseGame(document.hidden||platformPaused);
}
function practiceMove(a){
  const v=structuredClone(s),k=a.kind,e=v.embers;
  const fail=()=>new Response(JSON.stringify({error:'Действие недоступно в тренировке'}),{status:400});
  if(!v.hp&&k!=='return_home')return fail();
  if(k==='moon_start'||k==='moon_turn'){
    if(!dreamMove(v,a))return fail();
    return new Response(JSON.stringify(v));
  }
  if(v.moon)return fail();
  if(k==='prowl'||k.startsWith('wild_'))return trainingPack(v,a)?new Response(JSON.stringify(v)):fail();
  switch(k){
    case 'rescue':
      if(v.companion||!v.wolf||!closeTo(-3,2)||!v.inventory.includes('Лечебная трава'))return fail();
      v.inventory.splice(v.inventory.indexOf('Лечебная трава'),1);
      v.mercy+=v.wolf<35?1:2;
      Object.assign(v,{wolf:0,companion:true,guard:0,dodge:false,streak:0});
      v.xp+=18;v.events.push('Дымок теперь с тобой.');break;
    case 'scent':
      if(!v.companion||v.hunt!=='active'||v.trail||!v.boar||!closeTo(1,3))return fail();
      v.trail='scent';v.events.push('Дымок взял след.');break;
    case 'guide':
      if(v.trail!=='scent'||!v.boar||!closeTo(5,-3))return fail();
      Object.assign(v,{boar:0,trail:'found',guard:0,dodge:false,streak:0});v.xp+=18;
      v.events.push('Кабан ушёл. Сумка найдена.');break;
    case 'satchel':
      if(v.trail!=='found'||!closeTo(2,1))return fail();
      v.trail='returned';v.hunt='done';v.xp+=30;v.coins+=12;v.reputation+=3;v.armor='Плащ следопыта';
      v.events.push('Лиска вернула тебе плащ.');break;
    case 'move':
      if(a.analog){Object.assign(v,analogMove(v,a));v.streak=0;break}
      v.sx=v.sy=0;
      if(solid(v.region,v.x+a.dx,v.y+a.dy))return fail();
      v.x+=a.dx;v.y+=a.dy;v.streak=0;break;
    case 'choice':
      v.quest=a.value;
      if(a.value==='help'){v.inventory.push('Лечебная трава');v.mercy+=2}
      if(a.value==='steal'){v.coins+=5;v.shadow+=2}
      v.events.push('Лиска запомнила твой выбор.');break;
    case 'hunt':
      if(v.hunt==='new'){v.hunt='active';v.events.push(v.companion?'Найди следы у ручья.':'Принеси Лиске шкуру кабана.')}
      else if(v.inventory.includes('Шкура кабана')){
        v.inventory.splice(v.inventory.indexOf('Шкура кабана'),1);
        v.hunt='done';v.armor='Жилет';v.coins+=20;
        v.events.push('Лиска сшила тебе жилет.');
      }else return fail();
      break;
    case 'ember_start':Object.assign(e,{step:0,lane:Math.floor(Math.random()*6),chain:0,at:Date.now(),peak:0});break;
    case 'ember_stop':e.lane=null;break;
    case 'ember_hit':
      if(e.lane!==a.lane||e.step!==a.step)return fail();
      e.chain=Date.now()-e.at<2400?e.chain+1:1;e.at=Date.now();e.peak=Math.max(e.peak,e.chain);
      if(++e.step<8)e.lane=(e.lane+1+Math.floor(Math.random()*5))%6;
      else{
        e.lane=null;e.best=Math.max(e.peak,e.best);
        if(!e.won){v.coins+=12;v.xp+=15;e.won=true}
        v.events.push('Костёр спасён!');
      }
      break;
    case 'dodge':if(v.energy<18)return fail();v.dodge=true;v.energy-=18;break;
    case 'guard':v.guard=1;break;
    case 'attack':{
      const foe=a.target||'wolf',wolf=foe==='wolf';
      if(!['wolf','boar'].includes(foe)||!v[foe]||!(wolf?closeTo(-3,2):closeTo(5,-3)))return fail();
      v[foe]=Math.max(0,v[foe]-(v.weapon?18:12)-(v.guard?2:v.moons.cradle==='keep'&&!v.dodge?2:0));
      v.streak=v.last_foe===foe?(v.streak+1)%3:1;v.last_foe=foe;
      if(v[foe]){
        const hit=v.dodge?0:v.guard?(v.moons.cradle==='free'?1:3):wolf?9:12;
        v.hp=Math.max(0,v.hp-Math.max(0,hit-(v.companion&&v.streak===0?4:0)));
      }
      else{v.inventory.push(wolf?'Клык':'Шкура кабана');v.xp+=wolf?25:35;v.coins+=wolf?8:12;v.events.push(wolf?'Волк побеждён.':'Кабан побеждён.')}
      if(v.streak===0&&v.hp){v.hp=Math.min(100,v.hp+4);v.energy=Math.min(100,v.energy+8)}
      if(!v[foe]||!v.hp)v.streak=0;
      v.guard=0;v.dodge=false;break;
    }
    case 'gather':v.herbs.push([v.x,v.y]);v.inventory.push('Лечебная трава');break;
    case 'craft':if(!v.inventory.includes('Клык'))return fail();v.inventory.splice(v.inventory.indexOf('Клык'),1);v.weapon='Костяной коготь';break;
    case 'heal':if(!v.inventory.includes('Лечебная трава'))return fail();v.inventory.splice(v.inventory.indexOf('Лечебная трава'),1);v.hp=Math.min(100,v.hp+30);break;
    case 'retreat':case 'return_home':v.sx=v.sy=0;v.x=v.y=v.guard=0;v.dodge=false;if(k==='return_home')v.hp=100;break;
    case 'rest':v.hp=v.energy=100;break;
    default:return fail();
  }
  return new Response(JSON.stringify(v));
}
function practicePanel(){
  const done=!s.wolf&&s.hunt==='done'&&s.embers.won;
  $('practice').querySelector('p').textContent=done?'Тренировка завершена! Лиска в безопасности. В сетевом мире тебя ждут ещё 11 регионов.':'Сеть недоступна. Костёр '+(s.embers.won?'✓':'0/1')+' · Волк '+(!s.wolf?'✓':'0/1')+' · Лиска '+(s.hunt==='done'?'✓':'0/1');
  if(!s.wolf&&s.hunt==='done'){
    $('route').hidden=done;
    if(done)$('practice').open=true;
    if(done&&!$('restartPractice'))regionButton($('practice'),'Пройти ещё раз',()=>location.reload()).id='restartPractice';
  }
}

// Offline dream rules. Training never writes to the multiplayer profile.
function dreamMove(v,a){
 const m=v.moon,t=a.move;
 if(a.kind==='moon_start'){
   if(m||Math.abs(v.x)+Math.abs(v.y)>1||v.embers.lane!==null)return false;
   v.moon={id:'tutorial',step:0,life:72,focus:0,perks:[],pattern:0,turn:0,wave:0,enemy:13,hp:32,phase:'fight'};
   return true;
 }
 if(!m||a.step!==m.step||a.id!==m.id)return false;
 if(t==='exit'){v.moon=null;return true}
 if(m.phase==='fight'){
   const heavy=moonHeavy(m);
   let harm=heavy?22:7,damage=0;
   if(t==='cut'){damage=m.perks.includes('thorn')?19:14;m.focus++}
   else if(t==='parry'){damage=heavy?18:2;harm=heavy?0:4;if(heavy)m.focus+=2}
   else if(t==='burst'&&m.focus===3){damage=32;harm=m.focus=0}
   else return false;
   m.focus=Math.min(3,m.focus);
   m.hp=Math.max(0,m.hp-damage);m.turn++;
   if(m.hp)m.life=Math.max(0,m.life-Math.max(0,harm-(m.perks.includes('frost')?3:0)));
   if(!m.life)m.phase='lost';
   if(!m.hp)m.phase=m.wave===2?'oath':'gift';
 }else if(m.phase==='gift'&&['spring','thorn','frost'].includes(t)&&!m.perks.includes(t)){
   m.perks.push(t);m.wave++;m.turn=0;m.hp=32+16*m.wave;m.enemy=m.wave===1?3:8;
   if(t==='spring')m.life=Math.min(72,m.life+22);
   m.phase='fight';
 }else if(m.phase==='oath'&&['free','keep'].includes(t)){
   m.first=!v.moons.cradle;
   if(m.first){v.moons.cradle=t;v.xp+=24;
     if(t==='free'){v.reputation+=2;v.inventory.push('Зелье восстановления')}
     else v.essence+=2;
   }
   m.phase='won';
 }else return false;
 m.step++;return true;
}

// A separate, non-persistent training pack. No rewards leave this page.
function trainingPack(v,a){
 const k=a.kind,hit=(m,kind,damage)=>v.wild_hit={id:String(performance.now()),foe:m.id,kind,damage};
 if(k==='prowl'){
   let engaged=false;
   for(const m of v.pack){
     if(!m.hp)continue;
     const d=distanceTo(m,v);
     if(!packSafe(v)&&!engaged&&d<=1){
       engaged=true;
       if(m.mode==='warn'){m.mode='lunge';v.hp=Math.max(0,v.hp-7);hit(m,'hit',7)}
       else m.mode='warn';
       continue;
     }
     const moves=[[0,-1],[0,1],[1,0],[-1,0]].map(([i,j])=>({x:m.x+i,y:m.y+j}))
      .filter(p=>Math.max(Math.abs(p.x),Math.abs(p.y))<=8&&!solid(v.region,p.x,p.y)&&distanceTo(p,v)&&!v.pack.some(o=>o.hp&&o.x===p.x&&o.y===p.y));
     m.mode=d<=3&&!packSafe(v)?'chase':'roam';
     if(moves.length)Object.assign(m,m.mode==='chase'?moves.sort((p,q)=>distanceTo(p,v)-distanceTo(q,v))[0]:moves[Math.floor(Math.random()*moves.length)]);
   }
 }else{
   const m=v.pack.find(p=>p.id===a.foe);
   if(!m||!m.hp||distanceTo(m,v)>1||packSafe(v))return false;
   if(k==='wild_spare'&&m.hp<=m.max/2){m.hp=0;hit(m,'spare',0)}
   else if(k==='wild_strike'){m.hp=Math.max(0,m.hp-12);hit(m,'slash',12);m.mode='warn'}
   else if(m.mode==='warn'&&['wild_block','wild_dodge'].includes(k)){
     m.mode='stun';const dmg=k==='wild_dodge'?0:6;m.hp=Math.max(0,m.hp-dmg);hit(m,k.slice(5),dmg);
   }else return false;
   m.turn++;
   if(!m.hp)v.events.push('Тренировка · встреча завершена');
 }
 return true;
}
