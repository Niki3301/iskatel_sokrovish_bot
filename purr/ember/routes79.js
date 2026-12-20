/* A route picker is navigation only: no quests, queues, XP or position changes on click. */
function pathsAvailable79(){
 return !!(s?.rain&&s.hp)&&!practice&&!s.echo&&!s.moon&&s.embers.lane===null&&!s.rain.run
   &&!s.hunts?.run&&!s.bell?.battle;
}
function routeOptions79(){
 const entry=$('path79'),out=$('path79status'),cradle=s.region==='cradle';
 const caravan=entry.querySelector('[data-path79="caravan"]');
 for(const key of ['west','north','chapel'])entry.querySelector('[data-path79="'+key+'"]').disabled=!cradle;
 const chapter=entry.querySelector('[data-path79="story"]');
 chapter.textContent=goal()[0]||'Продолжить сюжет';
 entry.querySelector('[data-path79="hunt"]').disabled=!s.honors||!s.camp;
 caravan.disabled=!cradle||!rainMap76.sites.lantern_board;
 out.textContent=cradle?'':'Караван и входы в Город находятся в Колыбели. Арена доступна и здесь.';
}
function openPaths79(){
 if(!pathsAvailable79())return;
 cancelStep();routeOptions79();
 if(!$('path79').open)$('path79').showModal();
}
function syncPaths79(){
 const hidden=!pathsAvailable79();
 $('pathsOpen79').hidden=hidden;
 if(hidden&&$('path79').open)$('path79').close();
}
function setupPaths79(){
 $('pathsOpen79').onclick=openPaths79;
 $('pathsPrefs79').onclick=openPaths79;
 for(const b of $('path79').querySelectorAll('[data-path79]')){
   b.onclick=()=>{
     if(b.disabled||!pathsAvailable79())return;
     const key=b.dataset.path79;
     $('path79').close();
     if(key==='train')openDojo71();
     else if(key==='duel')openArena73();
     else if(key==='hunt')fieldMenu('Охота');
     else if(key==='story'){
       const [,x,y]=goal();
       if(closeTo(x,y)){tab('play');foldGoal(false);return}
       navigateTo(x,y);
     }else if(key==='caravan'){
       const site=rainMap76.sites.lantern_board;
       if(closeTo(site[0],site[1]))rainOpen76('lantern_board');else navigateTo(site[0],site[1]);
     }else if(key==='chapel')visitArch110();
     else if(s.region==='cradle')navigateTo(...rainMap76.entries[key]);
   };
 }
 const scale=$('stickSize79'),actions=$('fightSize79');
 const types=[['stickSize',scale,'normal',['small','normal','large']],['fightSize',actions,'normal',['normal','large']]];
 for(const [key,field,fallback,values] of types){
   let saved;
   try{saved=localStorage.getItem('purr.'+key)}catch{}
   field.value=values.includes(saved)?saved:fallback;
   function apply(){
     releaseStick();document.body.dataset[key]=field.value;dirty=true;
   }
   apply();
   field.onchange=()=>{
     apply();try{localStorage.setItem('purr.'+key,field.value)}catch{}
   };
 }
}
