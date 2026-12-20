const wardState120=()=>s?.rain?.ward120?.state||'';
function wardTile120(x,y){
 const gate=s?.rain?.ward120?.gate;
 return !!gate&&gate[0]===x&&gate[1]===y;
}
const wardOpen120=(x,y)=>wardTile120(x,y)&&wardState120()==='lit';

function drawWardTile120(x,y){
 if(wardState120()!=='lit')return;
 g.save();
 rainDiam76(x,y,25,'#4e7777','#c5efe0ad');
 g.strokeStyle='#c2dfc9';g.lineCap='round';g.lineWidth=1.6;
 g.beginPath();g.moveTo(x-15,y-4);g.lineTo(x-2,y+2);g.lineTo(x+15,y-6);g.stroke();
 g.strokeStyle='#77b8ae';g.beginPath();g.moveTo(x-14,y+3);g.lineTo(x-2,y+7);g.lineTo(x+7,y+3);g.stroke();
 for(const side of [-1,1]){
   const a=x+side*19;
   g.fillStyle='#25383f';g.fillRect(a-3,y-15,6,16);
   ellipse(a,y-17,4,4,'#c1fff2');
   const glow=haloSheet('ward120-gates',[[0,'#a4fff4a8'],[.46,'#77cfc74b'],[1,'#58a1a400']]);
   g.drawImage(glow,a-21,y-38,42,42);
 }
 g.restore();
}
function drawWardSeal120(x,y){
 if(wardState120()!=='sealed'||!zoomed)return;
 const [a,b]=[x-9,y-11];
 g.save();g.fillStyle='#553e55';g.strokeStyle='#c2a3bd';g.lineWidth=1.25;
 g.beginPath();g.ellipse(a,b,7,9,0,0,Math.PI*2);g.fill();g.stroke();
 g.beginPath();g.moveTo(a-4,b+3);g.lineTo(a,b-4);g.lineTo(a+4,b+3);g.stroke();g.restore();
}
function drawWardClue120(x,y){
 const state=wardState120();
 if(!state||!zoomed||Math.abs(x-camera.x)>c.width/(2*camera.k)+30||Math.abs(y-camera.y)>c.height/(2*camera.k)+40)return;
 g.save();
 if(state==='lit'){
   const f=reduced?0:Math.sin(clock*.008);
   const glow=haloSheet('ward120-candle',[[0,'#ffdea68c'],[.44,'#e5af5855'],[1,'#c7872500']]);
   g.drawImage(glow,x-15,y-51,46,46);
   ellipse(x+8,y-27,3,5+f*.7,'#ffdf9a');
   ellipse(x+8,y-26,1.3,2.7,'#fff8df');
 }else{
   g.translate(x+10,y-20);g.rotate(Math.PI/4);g.fillStyle='#66566c';g.strokeStyle='#e2b9d1';
   g.fillRect(-3,-3,6,6);g.strokeRect(-3,-3,6,6);
 }
 g.restore();
}
let choosingWard120=false;
function renderWard120(){
 const root=$('archWard120');
 if(!root)return;
 root.replaceChildren();
 if(!s.rain?.ward120)return;
 const state=wardState120();
 root.dataset.state=state;
 info(root,'Печать у часовни','h3');
 if(state){
   const status=info(root,state==='lit'?'Лампада горит. Между часовней и Крышами дозора открыт боковой проход.':'Печать цела. Боковой проход закрыт; Старая арка и Северная лестница открыты.','p');
   status.setAttribute('role','status');status.tabIndex=-1;
   if(state==='lit'){
     const b=regionButton(root,'К Крышам дозора через боковой проход',()=>{
       $('arch110').close();navigateTo(...rainMap76.sites.roof.slice(0,2));
     },'huntGold');
     b.dataset.wardRoute='roof';
   }
   return;
 }
 info(root,'Лампада рассеет печать и откроет короткий проход к Крышам дозора. Если не трогать печать, останется прежняя дорога. Выбор сохраняется.','p');
 const buttons=info(root,'','div');buttons.className='archRoutes110';
 const notice=info(root,'','small');notice.setAttribute('role','status');
 for(const [value,title] of [['lit','Зажечь лампаду'],['sealed','Сохранить печать']]){
   const b=regionButton(buttons,title,async()=>{
     if(choosingWard120||wardState120())return;
     choosingWard120=true;for(const button of buttons.children)button.disabled=true;
     try{
       if(await act({kind:'chapel_ward',value})){
         dirty=true;renderWard120();root.querySelector('[role=status]')?.focus();
       }
       else{notice.textContent=$('msg').textContent||'Подойди к плите и попробуй снова.'}
     }finally{
       choosingWard120=false;for(const button of buttons.children)button.disabled=false;
     }
   },'huntGold');
   b.dataset.wardChoice=value;
 }
}
