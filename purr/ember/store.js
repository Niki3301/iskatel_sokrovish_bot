// Cosmetic entitlement only. Paid appearance has no server stats or inventory value.
const nightId='purr_moon_night';
let nightOwned=false,nightEquipped=false,shopApi=null,offer=null,shopBusy=false,previewTimer;
function wearsNight(){return preview||(nightOwned&&nightEquipped)}
function nightSparkles(x,y,dir){
 if(reduced||quality==='low')return;
 g.save();
 for(let i=0;i<7;i++){
   const age=(clock/1450+i/7)%1;
   const a=x-dir*(10+age*(walk?52:24)),b=y-age*35+4*Math.sin(i*3+age*7);
   g.globalAlpha=Math.sin(age*Math.PI)*.9;
   g.fillStyle=i%2?'#fff5b4':'#87edff';g.fillRect(a-2,b,5,1);g.fillRect(a,b-2,1,5);
 }
 g.restore();
}
function repaintSkin(){
 $('outfit').hidden=!preview;
 $('trySkin').textContent=nightOwned?(nightEquipped?'Снять образ':'Надеть образ'):preview?'Снять примерку':'Примерить · 12 с';
 dirty=true;
 if(s)render();
}
function skinPreview(){
 if(!s||shopBusy)return;
 clearTimeout(previewTimer);clearTimeout(caseTimer);tryCase='';
 if(nightOwned){
   nightEquipped=!nightEquipped;
   try{storage?.setItem('purr.wear.night',nightEquipped?'on':'off')}catch{}
 }else{
   preview=!preview;
   if(preview)previewTimer=setTimeout(()=>{preview=false;repaintSkin()},12000);
 }
 if($('boutique').open)$('boutique').close();
 if(wearsNight())tab('play');
 repaintSkin();
}
function shopState(message){
 $('shopStatus').textContent=message;
 $('recoverSkin').hidden=!isYa||nightOwned;
 $('recoverSkin').disabled=shopBusy;
 $('trySkin').disabled=shopBusy;
 const b=$('buySkin');
 b.hidden=!offer||nightOwned;
 b.disabled=shopBusy;
 if(!b.hidden)b.textContent='Купить · '+offer.price;
}
async function refreshStore(){
 if(caseBusy||shopBusy||!isYa||!ysdk)return;
 shopBusy=true;offer=null;shopState('Проверяем покупки…');
 let message='Покупки пока недоступны.';
 try{
   shopApi=await ysdk.getPayments();
   const purchases=await shopApi.getPurchases();
   if(!Array.isArray(purchases))throw Error();
   ownedCases=confirmedGoods(purchases);awaitingSync.clear();
   try{selected=storage?.getItem('purr.outfit')||''}catch{}
   const products=await shopApi.getCatalog().catch(()=>[]);
   caseCatalog=products.filter(p=>p.price&&p.priceCurrencyCode);
   nightOwned=purchases.some(item=>item.productID===nightId);
   if(nightOwned){
     clearTimeout(previewTimer);preview=false;nightEquipped=true;
     try{nightEquipped=storage?.getItem('purr.wear.night')!=='off'}catch{}
     message='Облик куплен навсегда.';
   }else{
     const catalog=caseCatalog;
     offer=catalog.find(item=>item.id===nightId&&item.price&&item.priceCurrencyCode);
     if(offer)message='Разовая покупка для аккаунта Яндекса.';
   }
 }catch{offer=null}
 finally{shopBusy=false;shopState(message);repaintSkin();drawVault()}
 if(s?.gold_shop)await goldPayment(false);
}
async function buyNight(){
 if(caseBusy||shopBusy||nightOwned||!offer||!shopApi||paused)return;
 shopBusy=true;shopState('Ожидаем подтверждения Яндекса…');
 let message='Покупка не завершена. Проверь список покупок.';
 try{
   const purchase=await shopApi.purchase({id:nightId});
   if(purchase?.productID!==nightId)throw Error();
   clearTimeout(previewTimer);preview=false;
   nightOwned=nightEquipped=true;
   try{storage?.setItem('purr.wear.night','on')}catch{}
   message='Облик получен и надет.';
 }catch{offer=null}
 finally{shopBusy=false;shopState(message);repaintSkin()}
}
function setupStore(){
 const d=$('boutique');
 $('atelier').onclick=async()=>{
   if(busy&&pulseJob)await pulseJob;
   if(!s||busy||d.open||s.echo||s.embers.lane!==null)return;
   releaseKeys();target=null;routeState();
   shopPage=0;drawVault();$('vaultStatus').textContent='';$('checkVault').hidden=!isYa;
   $('checkVault').onclick=refreshStore;
   $('rack').append($('wardrobe'));d.showModal();d.scrollTop=0;
 };
 d.onclose=()=>$('closet').append($('wardrobe'));
 $('shopClose').onclick=()=>d.close();
 $('recoverSkin').onclick=refreshStore;
 $('buySkin').onclick=buyNight;
 shopState(isYa?'Покупки через Яндекс Игры.':'Здесь доступна примерка. Покупки только в Яндекс Играх.');
}
