// Original arena silhouettes and tactical cues. Geometry carries meaning without color.
const dojoSVG72='http://www.w3.org/2000/svg';
const dojoShapes72={
 predator:[
  ['M12 47C1 44 2 28 11 25C8 32 13 38 22 42','stroke'],
  ['M12 43l9-10 18 2 10-7 12 3 4 9-9 5-15-1-8 9H24l-5-3-7 1Z','body'],
  ['M44 34l3-17 8 11 12-10-3 15M28 52l-6 7H12m38-16 12 7 6-1','stroke'],
  ['M53 37l6-3','detail']],
 guard:[
  ['M17 49l3-14 16-11 20 7 6 19-16 11H25Z','body'],
  ['M23 33l-2-15 13 7 12-10 2 14M25 51l-4 9h-8m38-2 2 2h11','stroke'],
  ['M33 36l11-6 16 6-2 13-13 9-11-8Z','plate'],
  ['M45 37v13m-5-7h10M28 31l4-1','detail']],
 echo:[
  ['M14 54c5-13 0-23-8-28 3 19-4 22-4 25 0 7 10 5 12 3M58 44l9-6-4 10 7 3-10 3','wisp'],
  ['M12 57l10-17L31 34l5-9 10 3 10-7 7 16-10 9-10 2-9 10Z','body'],
  ['M35 32l1-15 9 10 11-13-1 13M28 56l-13 7 14-1','stroke'],
  ['M46 35l8-2M28 46l7-1','detail']],
 rival:[
  ['M12 52l4-18 17-11 20 3 8 17-6 14H22Z','body'],
  ['M17 36L12 18l13 11M44 28l10-17 2 20M17 52l-5 7m43-7 7 7','stroke'],
  ['M28 39l7-4m9-1 5 3m-12 9 7 1','detail']]
};
const dojoWeapons85={
 claws:'M57 44l10-15m-7 17 10-10m-9 13 10-5',
 chaser:'M7 16h12m-7 5h10M60 26l8 3-6 7',
 hammer:'M57 50l5-25m-9 0 2-11 17 4-2 10Z',
 sentinel:'M53 37l10 2 3 8-8 12-6-10Z',
 chain:'M52 48q9-22 14-13t3 14q-1 6-7 4',
 phantom:'M7 54q16-10 14-34 2 21 8 26l-5 12-4-4-5 4Z',
};
function figure72(parent,type,kit){
 const svg=document.createElementNS(dojoSVG72,'svg');
 svg.setAttribute('viewBox','0 0 72 64');
 svg.setAttribute('aria-hidden','true');
 svg.classList.add('dojoFigure72');
 svg.dataset.figure=type;
 for(const [d,kind] of dojoShapes72[type]){
   const p=document.createElementNS(dojoSVG72,'path');p.setAttribute('d',d);p.classList.add(kind);
   svg.append(p);
 }
 if(dojoWeapons85[kit]){
   const w=document.createElementNS(dojoSVG72,'path');
   w.setAttribute('d',dojoWeapons85[kit]);w.classList.add('dojoWeaponShape85');
   svg.dataset.kit=kit;svg.append(w);
 }
 parent.append(svg);
 return svg;
}
function dojoCue72(cell,kind){
 const svg=document.createElementNS(dojoSVG72,'svg');
 svg.setAttribute('viewBox','0 0 36 36');
 svg.setAttribute('aria-hidden','true');
 svg.classList.add('dojoCue72');
 svg.dataset.cue=kind;
 const p=document.createElementNS(dojoSVG72,'path');
 p.setAttribute('d',kind==='lunge'?'M12 4H4v8m20-8h8v8m-28 12v8h8m20-8v8h-8M18 10v16m-8-8h16':
     kind==='sweep'?'M3 25Q16 3 33 12M6 32Q18 14 31 18M12 32Q22 21 29 24':
       'M18 5l12 13-12 13L6 18Z');
 svg.append(p);cell.append(svg);return svg;
}
function dojoSound72(key){
 if(!audio||!soundOn)return;
 if(key==='flurry'||key==='cross'){
   noise(.055,.105,key==='flurry'?3050:1650);tone(300,140,.13,.09,'triangle');
 }else if(key==='windup'||key==='slam'){
   tone(key==='windup'?140:84,50,.22,.11,'triangle');noise(.09,.13,420);
 }else if(key==='hook'||key==='catch'){
   tone(700,300,.13,.10,'triangle');noise(.06,.08,2100);
 }else if(key==='shade'||key==='return_shade'){
   tone(480,760,.17,.08,'sine');tone(870,610,.11,.06,'sine',.06);
 }else if(['pounce','backstep','rake'].includes(key)){
   noise(.08,.15,2100);
   tone(240,110,.14,.12,'triangle',.015);
   if(key==='rake')noise(.055,.11,2900);
 }else if(['parry','bash','riposte','brace'].includes(key)){
   tone(510,330,.18,.10,'triangle');tone(735,520,.12,.064,'sine',.04);
 }else if(['decoy','slip','ambush'].includes(key)){
   tone(390,590,.15,.10,'sine');tone(670,920,.17,.057,'sine',.09);
 }else sample('click',.10);
}
