// Anchors in the original 230px form cells: eye, far eye, fur, paw boundaries,
// shoulder height and the leading forepaw pivot. Separate from server stats.
const anatomy57=[
 [196,70,222,'#df8432',91,133,188,153,151],
 [196,53,215,'#acabb1',97,134,186,154,157],
 [182,64,207,'#594153',92,127,175,155,149],
 [149,65,171,'#beb6a3',78,112,149,164,128],
 [179,70,201,'#9b682c',91,128,168,155,140],
 [187,51,211,'#c7c1af',96,134,176,154,155],
 [187,56,211,'#956743',87,133,176,155,148],
 [200,50,222,'#bf7237',86,134,185,155,155],
 [192,41,211,'#ded1b2',93,135,177,166,153],
 [192,60,215,'#473a6d',92,135,182,155,155],
 [191,44,212,'#cc7530',91,134,181,154,151],
 [185,54,205,'#243132',92,132,174,155,149],
 [176,56,198,'#cdbadd',79,119,166,156,142],
 [191,49,212,'#cb803b',59,118,169,156,145],
 [172,48,193,'#e1ccd5',101,130,176,168,151]
];
function action57(slot){
 if(!s.hp)return ['fallen',reduced?1:Math.min(1,Math.max(0,(clock-hurtAt)/450))];
 if(reduced)return ['idle',0];
 for(const [name,start,duration] of [['dodge',dodgeAt,320],['hurt',hurtAt,180],['attack',attackAt,320],['guard',guardAt,360]]){
  const t=(clock-start)/duration;
  if(t>=0&&t<1)return [name,t];
 }
 if(s.guard)return ['guard',.5];
 if(slot>=4&&slot<12)return [running?'run':'walk',((walk?Math.max(0,clock-walk.at):gaitTime)/STEP_MS)%1];
 return ['idle',clock/3400%1];
}
function gait57(id,mode,t){
 const angle=t*2*Math.PI,peak=Math.sin(t*Math.PI);
 const stride=mode==='run'?1.45:mode==='walk'?1:0;
 const swipe=mode==='attack'?Math.sin(Math.PI*Math.min(1,Math.max(0,(t-.14)/.84))):0;
 const brace=mode==='guard'?peak:mode==='fallen'?t:0;
 const roll=mode==='dodge'?peak:0,hit=mode==='hurt'?peak:0;
 const sway=mode==='idle'&&!reduced?Math.sin(angle*2+id):0;
 return {angle,stride,swipe,brace,roll,hit,sway,
  lift:stride*6*Math.abs(Math.sin(angle))+sway*2+roll*6,
  bow:brace*14+hit*6+swipe*5,tilt:swipe*.095+brace*.075-hit*.12-roll*.075,
  blink:mode==='fallen'||hit>.6||(mode==='idle'&&!reduced&&(t+.07*id)%1>.957)};
}
// A pivoted cutout rig. Keep paw roots under the chest and draw the far legs first.
function rig57(ctx,src,id,mode,t){
 const [eye,y,far,fur,a,b,c,h,pivot]=anatomy57[id];
 const {angle,stride,swipe,brace,roll,hit,sway,lift,bow,tilt,blink}=gait57(id,mode,t);
 const ox=id%5*230,oy=Math.floor(id/5)*230;
 // Trim bleed from adjacent cells and overlap roots under the fur.
 const part=(x,y,w,h)=>{
  const left=Math.max(x,2),right=Math.min(228,x+w);
  const bottom=Math.min(id<5?215:id<10?200:220,y+h);
  ctx.drawImage(src,ox+left,oy+y,right-left,bottom-y,left,y,right-left,bottom-y);
 };
 const edges=[0,a,b,c,230];
 const top=-lift+bow;
 if(id>=5&&id<10)ctx.translate(0,12);
 for(const i of [1,3,0,2]){
  const near=i===2,front=i>=2;
  const x=near?pivot:(edges[i]+edges[i+1])/2;
  const phase=angle+([0,Math.PI,Math.PI,0][i])+(front?.52:0);
  const reach=near?swipe*.78:front?-.09*swipe:0;
  const bend=stride*Math.cos(phase)*.26+reach+(front?1:-1)*(.18*brace-.48*roll);
  ctx.save();ctx.translate(x,h-2+top+(x-115)*tilt);ctx.rotate(-bend);
  const fold=Math.max(0,Math.sin(phase))*stride*.18+.14*brace+.24*roll;
  ctx.scale(1,1-fold-(top+(x-115)*tilt)/72);ctx.translate(-x,-h);
  // Round the lower edge where painted paws overlap in the source.
  const l=edges[i],r=edges[i+1],floor=id>=5&&id<10?200:217;
  if(ctx.roundRect){ctx.beginPath();ctx.roundRect(l,h-12,r-l,floor-h+12,[0,0,10,10]);ctx.clip()}
  part(l,h-12,r-l,242-h);ctx.restore();
 }
 ctx.save();ctx.translate(115,h+top);ctx.rotate(tilt);ctx.translate(-115,-h);
 // Tail or wing tips follow the body with a slight delay.
 const joint=id>=10?42:65;
 ctx.save();ctx.translate(joint,h-16);ctx.rotate(.034*sway+.042*stride*Math.sin(angle-.6)+.048*swipe);
 ctx.translate(-joint,16-h);part(0,0,joint+12,h+5);ctx.restore();
 part(joint,0,230-joint,h+5);
 if(blink){
  for(const [x,r] of [[eye,10],[far,4]]){
   ctx.fillStyle=fur;ctx.beginPath();ctx.ellipse(x,y,r+1,r*.74,-.08,0,Math.PI*2);ctx.fill();
   ctx.strokeStyle='#321e26';ctx.lineWidth=2.8;ctx.beginPath();ctx.moveTo(x-r,y-1);
   ctx.quadraticCurveTo(x,y+5,x+r,y-2);ctx.stroke();
  }
 }
 ctx.restore();
}

// A small, lazy, four-row animation sheet. Decode the matte once like hd_hero.
const sheets57=new Map();
function painted57(ctx,id,mode,t){
 if(quality==='low'||classicArt)return false;
 const key=id===0?'lynx57':id===10?'bastion57':null;
 if(!key)return false;
 const img=sheet(key);if(!img)return false;
 let lynx57=sheets57.get(key);
 if(!lynx57){
  const surface=document.createElement('canvas');
  surface.width=surface.height=img.naturalWidth;
  const p=surface.getContext('2d');p.drawImage(img,0,0);
  const rgba=p.getImageData(0,0,surface.width,surface.height);
  for(let i=3;i<rgba.data.length;i+=4)rgba.data[i]=(rgba.data[i]-202)*6;
  p.putImageData(rgba,0,0);
  surface.oncontextrestored=()=>{sheets57.delete(key);dirty=true};
  lynx57=surface;sheets57.set(key,surface);
 }
 const col=Math.min(3,Math.floor(t*4));
 const f=mode==='attack'?[12,13,14,15][col]:mode==='guard'||mode==='fallen'?2:
  mode==='hurt'?3:mode==='run'?8+col:mode==='walk'?4+col:
  mode==='dodge'?[8,9,9,10][col]:t>.956?1:0;
 const step=lynx57.width/4;
 const bob=mode==='idle'&&!reduced?2*Math.sin(t*4*Math.PI):0;
 // The winged lunge extends into the gutter of the previous cell.
 const lunge=id===10&&f===14;
 const y=id===10&&f>=12?step*3-5:step*(f>>2)+1;
 const sy=id===10&&f>=12?step+5:step-2;
 ctx.drawImage(lynx57,lunge?step*2-12:step*(f%4)+1,y,lunge?step+12:step-2,sy,0,-bob,230,230+bob);
 return true;
}
function formSprite(ctx,size,slot,id,pose){
 if(id===undefined){
  if(!usingForm())return false;
  id=s.archive.growth.active;
 }
 if(!Number.isInteger(id)||!anatomy57[id])return false;
 const src=hdAsset('forms');if(!src)return false;
 const [mode,t]=pose||['idle',reduced?0:clock/3400%1];
 ctx.save();ctx.scale(size/230,size/230);
 ctx.fillStyle=glows55[id];ctx.save();ctx.globalAlpha*=.23;
 ctx.beginPath();ctx.ellipse(0,-8,86,15,0,0,2*Math.PI);ctx.fill();ctx.restore();
 if(mode==='fallen'){ctx.translate(0,-7*t);ctx.rotate(-.14*t);ctx.scale(1,1-.26*t)}
 ctx.translate(-115,-210);
 if(!painted57(ctx,id,mode,t))rig57(ctx,src,id,mode,t);
 ctx.restore();return true;
}
function preview57(canvas){
 const name=canvas.dataset.motion||'idle';
 if(reduced||name==='idle')return ['idle',reduced?0:clock/3400%1];
 const duration={walk:630,run:420,attack:460,guard:640,dodge:480,hurt:300,fallen:650}[name];
 const t=Math.max(0,clock-Number(canvas.dataset.start))/duration;
 if(name==='walk'||name==='run')return [name,t%1];
 return t%2<1?[name,t%2]:['idle',0];
}
function motionMenu57(root){
 if(reduced)return;
 const canvas=$('growthArt'),label=info(root,'Движение в предпросмотре','label');
 label.htmlFor='preview57';
 const select=info(root,'','select');select.id='preview57';
 for(const [key,name] of Object.entries({idle:'Покой',walk:'Шаг',run:'Бег',attack:'Удар',guard:'Блок',dodge:'Уворот',hurt:'Ранение',fallen:'Поражение'}))select.add(new Option(name,key));
 select.onchange=()=>{canvas.dataset.motion=select.value;canvas.dataset.start=clock;lastPortrait55=-100;paintGrowth()};
}

// Match the weapon to the lead paw, in regalia's 60-unit coordinate space.
function paw57(ctx,id,mode,t){
 const col=Math.min(3,Math.floor(t*4));
 const atlas=id===0?'lynx57':id===10?'bastion57':null;
 const painted=quality!=='low'&&!classicArt&&atlas&&sheets57.has(atlas);
 if(painted){
  const anchors={
   attack:[[9,-4],[17,-20],[23,-21],[18,-5]],
   dodge:[[10,-9],[19,-17],[19,-17],[13,-4]],
   walk:[[12,-10],[13,-4],[14,-9],[10,-4]],
   run:[[10,-9],[19,-17],[13,-4],[10,-8]]
  };
  const [x,y]=anchors[mode]?.[col]||({hurt:[13,-12],guard:[9,-4],fallen:[10,-4]})[mode]||[7,-5];
  ctx.translate(x-12,y+5);
  if(mode==='attack'&&(col===1||col===2))ctx.rotate(-.63);
 }else{
  const {swipe,roll,stride,angle}=gait57(id,mode,t);
  ctx.translate((anatomy57[id][8]-115)*60/230-12+9*swipe-3*roll-4*stride*Math.cos(angle+.52),
    -8*swipe-6*roll-3*stride*Math.max(0,-Math.sin(angle+.52)));
  ctx.rotate(-swipe*.65);
 }
}
