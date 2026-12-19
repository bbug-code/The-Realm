'use strict'
const $=id=>document.getElementById(id),stage=document.querySelector('main')
const territories={
  Vaelgard:['Winter',315,235,[['Ironpeak',198,130],['Pinehaven',400,246],['Castle Blackfrost',101,425]]],
  Aurenfall:['Autumn',907,304,[['Copperwood',865,132],['Maplewick',908,456],['Autumn Citadel',1199,355]]],
  Eldoria:['Spring',941,914,[['Mistwater',1171,999],['Willowbend',839,1136],['Castle',872,798]]],
  Sunspire:['Summer',351,948,[['Pearlshore',182,1008],['Peach Grove',328,784],['Castle',431,1169]]]
}
const views=[['Overview',907,304,820,0,56],['Copperwood',865,132,152,-.22,32],['River bend',779,292,242,.35,42],
  ['Maplewick',908,456,172,.4,36],['Citadel cliff',1149,351,241,-.77,26],['Ascent',1142,282,242,-2.91,49],
  ['Forest floor',876,155,12,-.79,15],['Meadow',983,453,24,.32,22]]
const districtViews=[['Castle grounds',1161,365,125,-.47,58],['Your layout',1161,365,125,0,89.9],
  ['Gatehouse',1194,355,68,-1.36,20],['Harvest market',1151,364,15,-1.48,12],
  ['Homes',1120,351,53,1.29,29],['Ridge homes',1215,253,54,-1.48,23],
  ['Garden',1134,362,27,.15,38],['Apple orchard',1147,395,44,.19,40],['Maple fence',1149,330,19,3.12,10],
  ['Market overlook',1148,353,10,-1.72,-6,'vista'],['Market lane',1145,356,10,-3.01,9,'lane'],['Castle walk',1171,353,9,-1.75,4,'lane']]
const townViews={
  Copperwood:[['Copperwood',866,125,126,-.24,54],['Cottage lane',829,124,10,-.08,-5,'vista'],['Treehouse',913,128,79,-1.05,18,'tree'],
    ['Firefly stairs',913,128,18,-.51,8,'stairs'],['Inside library',913,128,15,0,-11,'room'],
    ['Layout',866,128,121,0,89.9],['Timber houses',854,115,36,.1,26],
    ['Goods stalls',877,130,23,0,72],['Stallfront',869,130,5.7,-.18,10],['Woodland inn',878,145,19,3.65,24],['Cottage',848,116,12,.48,-4,'vista'],['Library lane',912,133,9,-1.41,6,'lane']],
  Maplewick:[['Maplewick',917,454,132,.21,58],['Layout',917,454,135,0,89.9],['Fountain',909,450,28,.24,26],
    ['Riverside homes',908,435,45,.13,23],['Animal pen',890,466,25,.93,35],['Inn & stalls',913,471,44,-2.99,31]]
}
let town='',current='Aurenfall',flat=false,district=false,labels=true,active=0,renderer,world,camera,height
let x,z,span,yaw,pitch,scale,dirty=false
let shadowRegion=null,compactGraphics=false
let libraryView='',showLibrary,sun,sky
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v))
function button(parent,text,fn){
  const b=document.createElement('button');b.textContent=text;b.onclick=fn;$(parent).append(b);return b
}
function init(){
  const T=THREE
  renderer=new T.WebGLRenderer({canvas:$('scene'),antialias:true,alpha:true,preserveDrawingBuffer:true})

  const gl=renderer.getContext(),debug=gl.getExtension('WEBGL_debug_renderer_info')
  compactGraphics=navigator.deviceMemory<=4||!!(debug&&/SwiftShader|llvmpipe|Basic Render Driver/i.test(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL)))
  renderer.toneMapping=T.ACESFilmicToneMapping
  renderer.toneMappingExposure=1.04
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
  renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true
  world=new T.Scene()
  camera=new T.PerspectiveCamera(36,1,.45,4000)
  sun=new T.DirectionalLight(0xffe4b5,2.32)
  sun.position.set(530,530,460);sun.target.position.set(904,0,308)
  sun.castShadow=true;sun.shadow.mapSize.setScalar(Math.min(compactGraphics?2048:4096,renderer.capabilities.maxTextureSize))
  Object.assign(sun.shadow.camera,{left:-475,right:475,top:435,bottom:-435,near:10,far:1500})
  sun.shadow.normalBias=.17;sun.shadow.bias=-.000045
  sky=new T.HemisphereLight(0xfff4e3,0xceb797,1.58)
  world.add(sun,sun.target,sky)
  height=buildAurenfall(world)
  buildCitadel(world,height)
  showLibrary=buildLibrary(world)
  groundShade(world)
}
const pressed=(b,on)=>b.setAttribute('aria-pressed',String(on))
function menu(open){
  $('menu').hidden=!open
  $('territories').setAttribute('aria-expanded',String(open))
}
for(const [name,[season]] of Object.entries(territories)){
  const b=button('menu',name,()=>{current=name;menu(false);mode(name!=='Aurenfall'||!height)})
  b.innerHTML+='<span>'+season+' · '+(name==='Aurenfall'?'3D':'Parchment')+'</span>'
}
$('territories').onclick=()=>menu($('menu').hidden)
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#menu,#territories'))menu(false)})
function mode(paper,castle=false,settlement=''){
  town=settlement
  district=castle
  flat=paper
  const [season,cx,cz,points]=territories[current]
  $('name').textContent=town||(district?'Autumn Citadel':current)
  $('season').textContent=town?'Aurenfall   /   Town':district?'Aurenfall   /   Castle grounds':season+'   /   '+(flat?'Parchment':'Landscape')
  $('land').hidden=current!=='Aurenfall'||!height
  $('paper').hidden=!flat;$('scene').hidden=flat;$('north').hidden=flat
  $('hint').textContent=flat?'Drag to pan  ·  Scroll to zoom':'Drag to orbit  ·  Shift + drag to pan  ·  Scroll to zoom'
  $('citadel').hidden=$('land').hidden
  pressed($('citadel'),district);pressed($('land'),!flat&&!district);pressed($('reference'),flat);pressed($('labels'),labels)
  Array.from($('menu').children).forEach((b,i)=>pressed(b,Object.keys(territories)[i]===current))
  $('pins').replaceChildren();$('views').replaceChildren()
  for(const [name] of points){
    const pin=document.createElement('span');pin.textContent=name;$('pins').append(pin)
  }
  const options=flat?[['Overview',cx,cz,840],...points.map(p=>[...p,330])]:district?districtViews:town?townViews[town]:views
  if(town)button('views','← Aurenfall',()=>mode(false))
  options.forEach(([name,a,b,size,angle=0,tilt=80,library=''],i)=>button('views',name,()=>{
    if(options===views&&townViews[name])return mode(false,false,name)
    libraryView=library
    $('hint').textContent=library==='room'?'Drag to look around  ·  Scroll to zoom':flat?'Drag to pan  ·  Scroll to zoom':'Drag to orbit  ·  Shift + drag to pan  ·  Scroll to zoom'
    $('north').hidden=flat||library==='room'
    document.querySelector('aside').hidden=library==='room'
    x=a;z=b;span=size;yaw=angle;pitch=tilt*Math.PI/180;active=i;draw()
  }))
  $('views').children[town?1:0].click()
}
function draw(){
  if(!dirty){dirty=true;requestAnimationFrame(render)}
}
let settling=0
function navigating(){
  clearTimeout(settling)
  settling=setTimeout(()=>{settling=0;draw()},180)
}
// Snap the sun's shadow volume to a neighborhood. Keep the same map while
// orbiting there, and restore the large volume when zoomed out.
function frameSun(center,distance){
  const radius=distance<64?105:distance<190?265:505
  const snap=radius*.52
  const u=radius===505?904:Math.round(center.x/snap)*snap
  const v=radius===505?308:Math.round(center.z/snap)*snap
  if(shadowRegion?.radius===radius&&shadowRegion.u===u&&shadowRegion.v===v)return
  shadowRegion={radius,u,v}
  sun.target.position.set(u,40,v)
  sun.position.set(u-408,395,v+321)
  const c=sun.shadow.camera
  Object.assign(c,{left:-radius,right:radius,top:radius,bottom:-radius})
  c.updateProjectionMatrix()
  sun.shadow.normalBias=radius*.00046
  sun.shadow.bias=-.000042
  renderer.shadowMap.needsUpdate=true
}
function render(){
  dirty=false
  const w=stage.clientWidth,h=stage.clientHeight
  if(!h||!w)return
  scale=Math.min(w,h*1.18)/span
  const inside=libraryView==='room',lane=libraryView==='lane'||libraryView==='vista'
  const outside=libraryView==='stairs'||libraryView==='tree'
  showLibrary?.(outside,inside,w,h)
  if(flat){
    const size=1254*scale
    const edge=(length)=>Math.min(627,length/(2*scale))
    x=clamp(x,edge(w),1254-edge(w));z=clamp(z,edge(h),1254-edge(h))
    $('paper').style.backgroundSize=size+'px '+size+'px'
    $('paper').style.backgroundPosition=(w/2-x*scale)+'px '+(h/2-z*scale)+'px'
  }else{
    const T=THREE
    // Supersample up to a 4K pixel budget on desktop.
    const ratio=Math.min(settling?1:Math.max(2,devicePixelRatio),Math.sqrt((compactGraphics?3145728:8388608)/(w*h)),renderer.capabilities.maxTextureSize/Math.max(w,h))
    if(renderer.getPixelRatio()!==ratio)renderer.setPixelRatio(ratio)
    camera.far=inside?18:4000
    if(renderer.domElement.clientWidth!==w||renderer.domElement.clientHeight!==h)renderer.setSize(w,h)
    camera.fov=inside?span*5:lane?57:36
    camera.aspect=w/h;camera.updateProjectionMatrix()
    const distance=h/(2*scale*Math.tan(Math.PI/10))
    const keep=clamp(1-Math.hypot(x-1196,z-355)/21,0,1)
    const center=new T.Vector3(x,span>450?9:height(x,z)+(span<35?2:3)+keep*14,z)
    // Frame the whole cliff while orbiting, then follow the ground on close zooms.
    const cliff=clamp((145-Math.hypot(x-1149,z-330))/85,0,1)
    center.y+=(56-center.y)*cliff*clamp((span-135)/95,0,1)
    camera.position.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)).multiplyScalar(distance).add(center)
    camera.position.y=Math.max(camera.position.y,height(camera.position.x,camera.position.z)+4)
    camera.lookAt(center)
    if(lane){
      camera.position.y=center.y+2.3+Math.sin(pitch)*distance
      if(libraryView==='vista')center.y+=3.2
      camera.lookAt(center)
    }else if(outside){
      center.y=libraryView==='stairs'?33:51
      camera.position.y=center.y+Math.sin(pitch)*distance
      camera.lookAt(center)
    }else if(inside){
      camera.position.set(913,44.18,123.65)
      camera.rotation.set(pitch,yaw,0,'YXZ')
    }
    if(!inside)frameSun(center,distance)
    else shadowRegion=null
    renderer.toneMappingExposure=inside?.96:outside?1.05:1.12
    sun.intensity=outside?.39:inside?.18:2.88
    sky.intensity=outside?.71:inside?.95:1.78
    sky.color.setHex(outside?0xa8bee8:inside?0xffe6c0:0xd3d9ff)
    world.fog=lane?new T.FogExp2(0x9aabb9,.012):new T.FogExp2(outside?0x80998d:0xb9c4db,(inside?.18:.43)/Math.max(105,distance))
    world.background=!outside&&!inside&&distance<125?new T.Color(0xd4d8cd):null
    for(const object of world.children){
      if(object.isMesh||object.name==='Aurenfall settlements')object.visible=!inside
      const limit=object.userData.detailRange
      if(limit)object.visible=!inside&&object.boundingSphere.distanceToPoint(camera.position)<limit
    }
    setMeshDetail(camera,inside,compactGraphics)
    renderer.render(world,camera)
    $('arrow').style.transform='rotate('+(-yaw)+'rad)'
  }
  Array.from($('views').children).forEach((b,i)=>pressed(b,i===active+Number(!!town)&&active>=0))
  territories[current][3].forEach(([,u,v],i)=>{
    const pin=$('pins').children[i]
    let px=w/2+(u-x)*scale,py=h/2+(v-z)*scale,visible=true
    if(!flat){
      const p=i===2?new THREE.Vector3(1202,123,355).project(camera):new THREE.Vector3(u,height(u,v)+1,v).project(camera)
      px=(p.x+1)*w/2;py=(1-p.y)*h/2;visible=Math.abs(p.z)<1&&span>62
    }
    pin.hidden=!labels||!visible||!!town||px<55||px>w-55||py<58||py>h
    pin.style.left=px+'px';pin.style.top=(py-19)+'px'
  })
}
function zoom(f){span=clamp(span*f,flat?120:town==='Copperwood'?5:9,libraryView==='room'?18:flat?1650:1180);active=-1;draw()}
function pan(dx,dy){
  if(libraryView==='room')return
  dy/=Math.sin(pitch)
  x=clamp(x-(dx*Math.cos(yaw)+dy*Math.sin(yaw))/scale,flat?0:587,flat?1254:1230)
  z=clamp(z-(dy*Math.cos(yaw)-dx*Math.sin(yaw))/scale,flat?0:22,flat?1254:595)
}
$('land').onclick=()=>mode(false);$('reference').onclick=()=>mode(true)
$('citadel').onclick=()=>mode(false,true)
$('reset').onclick=()=>$('views').children[town?1:0].click()
$('north').onclick=()=>{yaw=0;pitch=1.53;draw()}
$('plus').onclick=()=>zoom(.75);$('minus').onclick=()=>zoom(1.3333)
$('labels').onclick=()=>{labels=!labels;pressed($('labels'),labels);draw()}
stage.onwheel=e=>{e.preventDefault();navigating();zoom(Math.exp(clamp(e.deltaY,-250,250)*.0012))}
stage.oncontextmenu=e=>e.preventDefault()
const pointers=new Map()
function separation(){const [a,b]=pointers.values();return Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)}
stage.onpointerdown=e=>{
  if(e.target.closest('button'))return
  stage.setPointerCapture(e.pointerId);pointers.set(e.pointerId,e)
}
stage.onlostpointercapture=e=>pointers.delete(e.pointerId)
stage.onpointermove=e=>{
  const last=pointers.get(e.pointerId)
  if(!last)return
  navigating()
  const dx=e.clientX-last.clientX,dy=e.clientY-last.clientY
  if(pointers.size===2){
    const prev=separation();pointers.set(e.pointerId,e)
    zoom(Math.max(prev,1)/Math.max(separation(),1));pan(dx/2,dy/2)
  }else if(libraryView==='room'){yaw+=dx*.005;pitch=clamp(pitch+dy*.005,-1.3,1.3)}
  else if(flat||e.shiftKey||e.buttons===2)pan(dx,dy)
  else{yaw-=dx*.006;pitch=clamp(pitch+dy*.005,.14,1.55)}
  pointers.set(e.pointerId,e);active=-1;draw()
}
window.onresize=draw
window.onkeydown=e=>{if(e.key==='Escape')menu(false);if(e.key==='Home')$('reset').click()}
try{init();$('status').hidden=true}
catch(e){console.error(e);$('status').textContent='3D unavailable. Enable WebGL and reload. Showing parchment.';setTimeout(()=>$('status').hidden=true,6000)}
mode(!height)
