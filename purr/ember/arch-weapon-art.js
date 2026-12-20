/* Painted cues read the server's view; they never advance a turn or affect forecast. */
const sentrySprite130=new Image();
let sentryArtReady130=false;
sentrySprite130.onload=()=>{sentryArtReady130=sentrySprite130.naturalWidth===672&&sentrySprite130.naturalHeight===448};
let sentryArtRequested130=false;
function archWeaponSentryFrame(run){
 const kind=run?.forecast?.kind;
 if(run?.status==='retry')return 1;
 if(run?.status==='passed'||(run?.fx?.damage??0)>=15)return 5;
 if(kind==='lunge')return 2;
 if(kind==='sweep')return 4;
 if((run?.fx?.harm??0)>0)return 3;
 return (run?.rev??0)%2===0?0:1;
}
function archWeaponPaintSentry(element,run){
 if(!element||!run)return;
 if(!sentryArtRequested130){sentryArtRequested130=true;sentrySprite130.src='ember/arch-sentry130.webp'}
 const cell=document.createElement('span');
 cell.className='arch-sentry130';
 cell.setAttribute('aria-hidden','true');
 const frame=archWeaponSentryFrame(run);
 cell.dataset.frame=frame;
 element.prepend(cell);
 const ready=()=>{if(sentryArtReady130&&cell.isConnected)cell.dataset.ready='true'};
 if(sentryArtReady130)queueMicrotask(ready);
 else sentrySprite130.addEventListener('load',ready,{once:true});
}
const archWeaponRack130={x:11,y:14,archWeaponRack:true,name:'Оружейная проба'};
function drawArchWeaponRack130(o,x,y){
 const left=camera.x-c.width/(2*camera.k),top=camera.y-c.height/(2*camera.k);
 if(x<left-35||x>2*camera.x-left+35||y<top-15||y>2*camera.y-top+55)return;
 if(zoomed){
   g.save();g.translate(x-12,y+5);
   ellipse(0,0,14,5,'#17151bbc');
   g.lineWidth=2;g.strokeStyle='#28232b';g.lineCap='round';
   g.beginPath();g.moveTo(-8,0);g.lineTo(-8,-27);g.lineTo(9,-24);g.lineTo(9,1);g.stroke();
   g.strokeStyle='#ad8860';g.lineWidth=.9;
   g.beginPath();g.moveTo(-7,-12);g.lineTo(8,-10);g.moveTo(-5,-28);g.lineTo(8,-26);g.stroke();
   g.strokeStyle='#7d939a';g.lineWidth=2.5;
   g.beginPath();g.moveTo(-3,-8);g.lineTo(-4,-21);g.moveTo(5,-9);g.lineTo(3,-22);g.stroke();
   g.strokeStyle='#c98550';g.lineWidth=2.8;
   g.beginPath();g.arc(-1,-18,4,0,4);g.stroke();
   ellipse(9,-25,2.1,2.1,'#ffb96b');
   g.restore();
 }
 points.push({name:o.name,o,a:x-12,b:y+5,iconOnly:!zoomed||distanceTo(o)>4});
}
function visitArchWeaponRack130(){
 if(!rainEnabled76()||!s.archWeapon||!s.hp)return;
 if(s.archWeapon.accessible)archWeaponOpenUI();
 else navigateTo(archWeaponRack130.x,archWeaponRack130.y);
}
