/* A route picker is navigation only: no quests, queues, XP or position changes on click. */
function routeOptions79(){
 const entry=$('path79'),out=$('path79status'),cradle=s.region==='cradle';
 for(const key of ['west','north'])entry.querySelector('[data-path79="'+key+'"]').disabled=!cradle;
 out.textContent=cradle?'':'Входы в Город находятся в Колыбели. Арена доступна и здесь.';
}
function openPaths79(){
 if(!s||practice||!s.hp)return;
 cancelStep();routeOptions79();
 if(!$('path79').open)$('path79').showModal();
}
function syncPaths79(){
 const hidden=practice||!s?.rain||!s.hp||!!s.echo||!!s.moon||s.embers.lane!==null||!!s.rain.run;
 $('pathsOpen79').hidden=hidden;
 if(hidden&&$('path79').open)$('path79').close();
}
function setupPaths79(){
 $('pathsOpen79').onclick=openPaths79;
 $('pathsPrefs79').onclick=openPaths79;
 for(const b of $('path79').querySelectorAll('[data-path79]')){
   b.onclick=()=>{
     if(b.disabled)return;
     const key=b.dataset.path79;
     $('path79').close();
     if(key==='train')openDojo71();
     else if(key==='duel')openArena73();
     else if(s.region==='cradle'){
       tab('play');navigateTo(...rainMap76.entries[key]);
     }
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
