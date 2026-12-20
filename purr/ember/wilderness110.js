// Presentation only. All props, actor feet, collision, nav and hit tests keep their original tiles.
function wildernessTile110(x,y){
 return ['cradle','forest','valley'].includes(s?.region)&&Math.max(Math.abs(x),Math.abs(y))<10;
}
function wildernessView110(p){
 if(!p||!['cradle','forest','valley'].includes(s?.region)||s.hunts?.run||
    s.echo||s.moon||s.bell?.battle||s.embers?.lane!=null)return 0;
 // Ease back into the usual camera before the City / any region edge.
 return Math.max(0,Math.min(1,(13-Math.max(Math.abs(p.x),Math.abs(p.y)))/5));
}
function wildernessWildSize110(m){
 const size=(m.opener?78:55)+Math.min(16,m.max*.11)+(m.elite?10:0);
 if(!wildernessTile110(m.x,m.y)||m.elite||m.shade||s.hunts?.run)return size;
 return size*(m.opener?.76:.78);
}
function wildernessLabelRank110(o,qx,qy){
 if(o.x===qx&&o.y===qy&&!o.remote)return 5;
 if(o.wild&&(o.wild.opener||o.wild.mode==='warn')||o.enemy===hitTarget&&clock-enemyHurtAt>=0&&clock-enemyHurtAt<420)return 4;
 if(o.npc&&!o.remote&&distanceTo(o)<=2)return 3;
 if(o.wild&&distanceTo(o)<=2||o.portal)return 2;
 return o.remote?0:1;
}
function wildernessLabels110(list,qx,qy){
 // Preserve draw and pointer precedence. Only reorder candidate labels.
 return [...list].sort((a,b)=>wildernessLabelRank110(b.o,qx,qy)-wildernessLabelRank110(a.o,qx,qy)||
   distanceTo(a.o)-distanceTo(b.o));
}
function wildernessGround110(ctx){
 if(!['cradle','forest','valley'].includes(s.region))return;
 if(openingGround160(ctx)){
   if(s.region==='cradle'&&!practice){
     // The new material is applied after meadow(); preserve the original creek silhouette.
     ctx.save();ctx.translate(450,285);ctx.scale(landScale(),landScale());ctx.translate(-450,-285);
     brook(ctx,seed160(92731));ctx.restore();archGround110(ctx);
   }
   return;
 }
 const [x,y]=iso(0,0);
 ctx.save();ctx.translate(x,y);ctx.scale(1,.54);
 // Blue tree shadows recede into the woodland. The broken earthen track is painted
 // into the cached ground layer; linework has no separate update or hit boxes.
 const leaf=ctx.createRadialGradient(0,-12,65,0,-12,335);
 leaf.addColorStop(0,'#1d334026');leaf.addColorStop(.45,'#17233749');leaf.addColorStop(.8,'#17192a36');leaf.addColorStop(1,'#11172800');
 ctx.fillStyle=leaf;ctx.fillRect(-340,-356,680,680);
 ctx.lineCap='round';
 for(const [w,color] of [[37,'#302b3072'],[23,'#866e575b'],[8,'#ceb28535']]){
   ctx.beginPath();ctx.moveTo(-137,95);ctx.bezierCurveTo(-76,77,-51,49,-18,15);
   ctx.bezierCurveTo(22,-30,65,-47,132,-48);
   ctx.lineWidth=w;ctx.strokeStyle=color;ctx.stroke();
 }
 const light=ctx.createRadialGradient(-15,8,2,-15,8,80);
 light.addColorStop(0,'#e1aa6d64');light.addColorStop(.5,'#ba814033');light.addColorStop(1,'#a4773c00');
 ctx.fillStyle=light;ctx.fillRect(-98,-76,165,165);
 ctx.restore();
 if(s.region==='cradle'&&!practice)archGround110(ctx);
}
function wildernessFrame110(){
 const amount=zoomed?wildernessView110(visual):0;
 if(amount<=0)return;
 const w=c.width/camera.k,h=c.height/camera.k;
 const tint=haloSheet('wilderness110-edge',[[0,'#06101b00'],[.47,'#06101b00'],[.75,'#0b142d24'],[1,'#0a102649']]);
 g.save();
 g.globalAlpha=amount;
 g.drawImage(tint,camera.x-w*.69,camera.y-h*.71,w*1.38,h*1.42);
 g.restore();
}
function wildernessBounce110(){
 const amount=zoomed?wildernessView110(visual):0;
 if(amount<=0)return;
 const [x,y]=iso(visual.x,visual.y);
 // Keep the soft pool under feet, never over the hero silhouette.
 const bounce=haloSheet('wilderness110-bounce',[[0,'#ffc98044'],[.36,'#ffb77829'],[1,'#eaa66700']]);
 g.save();g.globalAlpha=amount;g.drawImage(bounce,x-68,y-38,136,77);g.restore();
}
function wildernessFaunaAlpha110(m){
 if(!zoomed||s.first_night!=='danger'||!wildernessTile110(m.x,m.y)||m.opener||m.mode==='warn')return 1;
 return .59+.41*Math.max(0,Math.min(1,1-(distanceTo(m)-1)/3));
}
function wildernessBeacon110(x,y){
 ellipse(x,y+3,23,8,'#13182785');
 ellipse(x,y+2,15,4,'#16171e90');
 g.save();
 g.strokeStyle='#251f25';g.lineWidth=2.8;g.beginPath();
 g.ellipse(x,y+1,19,6,0,.08,Math.PI-.08);g.stroke();
 g.strokeStyle='#f8c779';g.lineWidth=1.5;g.stroke();
 g.restore();
}
