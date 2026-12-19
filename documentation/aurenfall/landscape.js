// Coordinates follow realm.png at its original 1254 px resolution. North is -Z.
function buildAurenfall(scene) {
  const T=THREE, V=T.Vector3, C=T.Color, PI=Math.PI
  let seed=7319
  const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
  const mix=(a,b,t)=>a+(b-a)*t, clamp=t=>Math.min(1,Math.max(0,t))
  const smooth=t=>clamp(t)**2*(3-2*clamp(t))
  const grid=Float32Array.from({length:65536},rand)
  function noise(x,z,s){
    x/=s;z/=s
    const i=Math.floor(x),j=Math.floor(z),a=smooth(x-i),b=smooth(z-j)
    const n=(p,q)=>grid[(p&255)+256*(q&255)]
    return mix(mix(n(i,j),n(i+1,j),a),mix(n(i,j+1),n(i+1,j+1),a),b)
  }
  const border=[[652,31],[713,36],[826,28],[914,20],[1042,38],[1110,82],[1168,117],[1214,176],[1232,225],[1225,320],[1234,387],[1227,483],[1170,490],[1092,508],[1069,535],[1048,552],[1017,562],[989,576],[973,595],[948,605],[915,586],[887,586],[862,570],[849,565],[836,519],[824,497],[834,464],[820,439],[776,404],[743,389],[724,368],[687,370],[644,340],[617,343],[578,329],[610,303],[602,273],[619,229],[642,211],[664,161],[689,130],[694,87],[682,62]]
  const canvas=document.createElement('canvas')
  canvas.width=730;canvas.height=640
  const ctx=canvas.getContext('2d')
  for(const [x,z] of border)ctx.lineTo(x-540,z)
  ctx.fill()
  const mask=ctx.getImageData(0,0,730,640).data
  const inside=(x,z)=>x>=540&&x<1270&&z>=0&&z<640&&mask[4*(Math.floor(x)-540+730*Math.floor(z))+3]>127
  const curve=points=>new T.CatmullRomCurve3(points.map(([x,z])=>new V(x,0,z)))
  const river=new Float32Array(730*640).fill(120), road=river.slice()
  function trace(field,points,radius,grade){
    const path=curve(points)
    const samples=path.getSpacedPoints(Math.ceil(path.getLength()))
    for(const [index,{x,z}] of samples.entries()){
      for(let j=Math.max(0,Math.floor(z-radius));j<=Math.min(639,z+radius);j++){
        for(let i=Math.max(540,Math.floor(x-radius));i<=Math.min(1269,x+radius);i++){
          const k=i-540+j*730
          const distance=Math.sqrt((x-i)**2+(z-j)**2)
          if(distance<field[k]){
            field[k]=distance
            if(grade)grade[k]=index/(samples.length-1)
          }
        }
      }
    }
  }
  trace(river,[[570,220],[648,250],[681,278],[714,305],[766,334],[839,339],[860,355],[861,398],[853,462],[868,501],[908,530],[938,555],[967,623]],56)
  trace(river,[[677,277],[721,275],[772,257],[816,262],[847,291],[859,330],[860,361]],56)
  trace(road,[[585,220],[659,202],[718,206],[768,185],[852,180],[903,229],[949,245],[963,295],[994,330],[989,394],[954,446],[946,503],[965,558],[973,608]],23)
  trace(road,[[964,308],[1021,289],[1060,274],[1091,238],[1114,222]],23)
  const trail=new Float32Array(road.length).fill(120),grade=new Float32Array(road.length)
  trace(trail,[[1114,222],[1147,228],[1180,248],[1173,261],[1112,276],
    [1104,290],[1168,301],[1180,313],[1151,326],[1149,351]],23,grade)
  for(let k=0;k<road.length;k++)road[k]=Math.min(road[k],trail[k])
  trace(road,[[989,367],[909,365],[855,369],[816,375],[756,370]],23)
  trace(road,[[864,183],[866,132]],23)
  trace(road,[[951,456],[908,456]],23)
  // Summit lanes join the existing switchbacks without rerolling the woods.
  const lanes=new Float32Array(road.length).fill(120)
  for(const route of [
    [[1149,330],[1149,342],[1157,347],[1178,355],[1183,355]],
    [[1149,342],[1144,349],[1144,373],[1144,405]],
    [[1149,344],[1132,345],[1126,350],[1126,370],[1131,375],[1144,376]],
    [[1122,337],[1127,338],[1128,345],[1126,350]],
    [[1133,339],[1133,346]],[[1121,353],[1126,353]],[[1123,369],[1127,369]]
  ])trace(lanes,route,10)
  const ridgeLane=new Float32Array(road.length).fill(120)
  const streets=new Float32Array(road.length).fill(120)
  for(const route of [
    [[865,141],[855,136],[855,127],[866,124],[882,124],[892,122]],
    [[866,136],[881,136],[889,135],[892,122]],[[865,139],[877,139]],
    // Meet the first tread on the east side of the library tree from the south.
    [[889,135],[898,136],[909,135],[916,133],[917.06,130],[917.06,128]],
    [[884,457],[895,457],[905,451],[921,451],[930,456]],
    [[894,442],[904,442],[923,442],[925,453]],
    [[905,442],[902,451],[901,465],[912,475],[927,474],[946,462]],
    [[917,442],[917,453],[923,461],[927,474]]
  ])trace(streets,route,7)
  // Narrow approaches connect the cottage thresholds to the shared lanes.
  for(const approach of [
    [[823,144],[828,143]],[[822,128],[829,127]],[[826,111],[833,111]],
    [[838,103],[839,107]],[[855,92],[855,101]],[[872,93],[872,100]],[[891,97],[887,103]],
    [[838,158],[840,153]],[[853,162],[852,154]],[[849,120],[852,125]],
    [[864,117],[864,124]],[[882,118],[882,124]],[[849,132],[855,132]],
    [[849,145],[854,141]],[[894,121],[890,124]],[[901,149],[897,144]],
    [[891,413],[892,419]],[[909,411],[909,418]],[[927,415],[926,420]],
    [[941,422],[938,427]],[[945,439],[940,440]],[[940,478],[935,471]],
    [[923,495],[920,490]],[[902,496],[902,491]],[[930,458],[939,459]]
  ])trace(streets,approach,4)
  const villageRoads=[
    [[865,156],[864,146],[863,140]],
    [[864,146],[853,155],[835,153],[828,143],[829,125],[833,111],[847,101],[868,99],[887,102],[895,111]],
    [[829,126],[839,122],[855,125],[869,122],[889,124]],
    [[873,100],[873,112],[872,122]],
    [[852,124],[855,136],[863,140],[883,137],[896,137],[898,146]],
    [[887,443],[880,430],[886,420],[905,418],[927,420],[939,429],[940,450],[945,463]],
    [[916,443],[916,431],[912,418]],
    [[903,474],[895,482],[900,491],[919,491],[931,480],[934,469],[946,462]]
  ]
  for(const route of villageRoads)trace(streets,route,7)
  const clearing=(x,z,cx,cz,w,d)=>1-smooth(Math.max(Math.abs(x-cx)-w,Math.abs(z-cz)-d)/12)
  const copper=(x,z)=>Math.max(clearing(x,z,852,128,41,45),clearing(x,z,893,123,18,38),clearing(x,z,908,128,22,13))
  const maple=(x,z)=>clearing(x,z,917,454,41,55)*smooth((dist(river,x,z)-11)/14)
  trace(ridgeLane,[[1215,231],[1207,232],[1206,252],[1207,274],[1205,302],[1197,317],[1180,313]],7)
  for(const z of [253,275])trace(ridgeLane,[[1206,z],[1215,z]],6)
  const dist=(field,x,z)=>field[Math.round(x)-540+730*Math.round(z)]??120
  const plot=(x,z,a,b,w,d)=>Math.exp(-(((x-a)/w)**2+((z-b)/d)**2))
  const rim=(x,z)=>Math.hypot(x-1149,(z-351)*1.16)+10*noise(x,z,13)+4*noise(x,z,4)
  // Continue the citadel along the eastern boundary and around the south shoulder.
  // The switchback grade is applied afterwards, cutting the road into this ridge.
  function extension(x,z){
    if(x<1090||z<194||z>435)return 0
    const grain=9*noise(x,z,14)+3*noise(x,z,4)-6
    const east=Math.max(1180-x,206-z,z-387)
    const south=Math.hypot((x-1159)*.81,(z-390)*1.35)-46
    return smooth((11-Math.min(east,south)-grain)/20)
  }
  function naturalHeight(x,z){
    const r=dist(river,x,z)
    const rough=0.55*noise(x,z,61)+0.29*noise(x,z,22)+0.16*noise(x,z,7)
    const hill=58*plot(x,z,914,30,150,85)+50*plot(x,z,1170,140,120,92)
      +52*plot(x,z,696,103,78,106)
      +26*plot(x,z,1104,478,142,52)+22*plot(x,z,780,281,52,40)
    const h=3+(hill+12)*(0.33+rough)+rough*4
    const base=mix(-3,3,smooth((r-6)/7))+(h-3)*smooth((r-11)/44)
    if(x<1050)return mix(mix(base,23,copper(x,z)),12,maple(x,z))
    if(z<194||z>435)return base
    const edge=rim(x,z)
    const top=80+rough*2
    const ridge=extension(x,z)
    return mix(base,top,Math.max(smooth((81-edge)/23),ridge))
  }
  // Fit one continuous rock face between the switchbacks. Pin the roadbed
  // and the high ridge, then relax the exposed banks between those anchors.
  const west=1074,north=200,width=137,depth=141
  const face=new Float32Array(width*depth),anchor=face.slice(),weight=face.slice()
  const foot=naturalHeight(1114,222)
  for(let j=0;j<depth;j++)for(let i=0;i<width;i++){
    const x=west+i,z=north+j,k=j*width+i,d=dist(trail,x,z)
    const natural=naturalHeight(x,z)
    const join=smooth(Math.min(i,j,width-1-i,depth-1-j)/14)
    const flank=smooth((x-1080-2*noise(x,z,9))/22)
    const rise=smooth((z-211-.09*(x-1140))/108)
    const shelf=smooth((x-1185+2*noise(x,z,10))/13)*smooth((z-206)/20)
    const mass=mix(natural,mix(foot,81,Math.max(rise,shelf)),join*flank)
    let target=mass,strength=1-join
    if(d<12){
      // Average nearby stations to remove the one-unit steps in the grade.
      let station=0
      for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++)station+=dist(grade,x+u,z+v)
      const t=station/9,bed=mix(foot,81,clamp(t/.785))
      // Follow the local normal of the road around the turns. The high
      // bank faces south along the traverses and east at the hairpins.
      const dx=dist(trail,x+1,z)-dist(trail,x-1,z)
      const dz=dist(trail,x,z+1)-dist(trail,x,z-1)
      const side=dz+dx*.65+clamp((mass-bed)/9)-clamp((bed-mass)/9)
      const lip=mix(-6.5,9,smooth(.5+side*.35))
      const cut=smooth((d-4.7)/4.8)*smooth(t*9)*smooth((.79-t)*10)
      target=mix(Math.min(81,bed+lip*cut),mass,smooth((d-8)/4))
      strength=1-smooth((d-5)/6)
    }
    if((x>=1199&&z>222)||dist(ridgeLane,x,z)<4){
      target=81
      strength=1
    }
    anchor[k]=face[k]=mix(natural,target,join)
    weight[k]=Math.max(strength,1-join)
  }
  for(let pass=0;pass<95;pass++){
    for(let j=1;j<depth-1;j++)for(let i=1;i<width-1;i++){
      const k=j*width+i
      const mean=(face[k-1]+face[k+1]+face[k-width]+face[k+width])*.25
      face[k]=mix(mean,anchor[k],weight[k])
    }
  }
  function height(x,z){
    const u=x-west,v=z-north
    if(u<0||v<0||u>=width-1||v>=depth-1)return naturalHeight(x,z)
    const i=Math.floor(u),j=Math.floor(v),k=i+j*width
    const h=mix(mix(face[k],face[k+1],u-i),mix(face[k+width],face[k+width+1],u-i),v-j)
    const exposed=smooth((dist(trail,x,z)-5)/4)*smooth(Math.min(u,v,width-1-u,depth-1-v)/12)
    return h+exposed*smooth((79-h)/5)*(noise(x,z,4)-.5)*1.5
  }
  // Woodland masses traced separately from the banks and clearings.
  const groves=[[791,107,70,72],[893,64,113,46],[971,139,87,75],[1052,109,100,64],
    [1126,146,70,51],[742,243,48,38],[786,219,54,24],[766,297,46,26],
    [917,253,52,43],[1062,454,45,25],[1186,442,50,39],[1157,392,42,34],[1060,375,35,26]]
  function woods(x,z){
    let v=0
    for(const [a,b,w,d] of groves) v=Math.max(v,plot(x,z,a,b,w,d))
    return clamp(1.65*v+0.6*noise(x,z,27)+0.3*noise(x,z,9)-0.61)
  }
  const material=new T.MeshStandardMaterial({vertexColors:true,roughness:1,flatShading:true,side:T.DoubleSide})
  function mesh(vertices,colors,indices,mat=material){
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
    geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
    geo.setIndex(indices);geo.computeVertexNormals()
    const obj=new T.Mesh(geo,mat);obj.receiveShadow=true;scene.add(obj)
    return obj
  }
  const weights=[],pavement=new C("#e1ded5")
  const vertices=[],colors=[],indices=[],water=[],wc=[],wi=[]
  const ground=new C(),moss=new C('#677938'),meadow=new C('#bc9856'),earth=new C('#91713e')
  const sand=new C('#e3bd80'),rock=new C('#88785c'),wet=new C('#426f6b'),foam=new C('#8fbfb0')
  const shale=new C('#736553'),sandstone=new C('#ae906d')
  const step=1,cols=719,rows=631
  const land=new Uint8Array(cols*rows)
  for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
    const x=540+i*step,z=j*step,h=height(x,z),r=dist(river,x,z),d=dist(road,x,z)
    const variation=noise(x,z,18),speck=noise(x,z,3)
    const f=woods(x,z)
    ground.copy(meadow).lerp(earth,variation).lerp(moss,clamp(f*1.15+noise(x,z,32)*.22+.28*Number(r<24)))
    const slope=Math.hypot(height(x+1,z)-h,height(x,z+1)-h)
    ground.lerp(rock,clamp(slope-.22+speck*.22))
    if(x>west&&x<west+width&&z>north&&z<north+depth){
      const band=h*.86+variation*3+.42*speck
      const exposure=smooth((slope-.28)/.85)
      ground.lerp(shale,exposure).lerp(sandstone,exposure*(.42+.31*Math.sin(band)+.19*Math.sin(band*2)))
      ground.multiplyScalar(1-.22*exposure*smooth((7-d)/2))
    }else if(slope>1.2)ground.multiplyScalar(.86+.15*Math.sin(h*.75+variation*3))
    const lane=dist(lanes,x,z)
    if(x>1105&&x<1219&&z>330&&z<409&&h>79){
      ground.lerp(moss,(.25+.32*variation)*smooth(Math.min(x-1105,1219-x,z-330,409-z)/9))
      ground.lerp(sand,1-smooth((lane-1.4)/2.6))
    }
    ground.lerp(sand,1-smooth((dist(ridgeLane,x,z)-1.1)/2.15))
    ground.lerp(moss,Math.max(copper(x,z),maple(x,z))*.32)
    ground.lerp(moss,1-smooth((Math.max(Math.abs(x-890),Math.abs(z-466))-5)/2))
    ground.lerp(sand,1-smooth((dist(streets,x,z)-1.55)/1.75))
    ground.lerp(sand,1-smooth((d-2.7)/3))
    const laneEdge=Math.min(lane,dist(streets,x,z))
    if(laneEdge<5)ground.lerp(moss,(.33+.51*smooth(laneEdge/3))*(1-smooth((laneEdge-3)/2)))
    const laid=1-smooth((dist(streets,x,z)-1.69-speck*.5)/1.54)
    weights.push(laid)
    ground.lerp(pavement,laid)
    ground.multiplyScalar(.76+speck*.36+noise(x,z,1)*.13)
    vertices.push(x,h,z);colors.push(...ground.toArray())
    water.push(x,.10*speck,z);wc.push(...wet.clone().lerp(foam,clamp((r-3)/8+speck*.15)).toArray())
    land[j*cols+i]=inside(x+step/2,z+step/2)
  }
  // Preserve the forest seed used after the original terrain pass.
  for(let i=0;i<360*316;i++)rand()
  function wall(a,b){
    const k=vertices.length/3
    for(const i of [a,b]){
      const [x,h,z]=vertices.slice(i*3,i*3+3)
      vertices.push(x,Math.max(0,h),z,x,-19,z)
      colors.push(.175,.099,.048,.048,.032,.024)
    }
    indices.push(k,k+1,k+2,k+2,k+1,k+3)
  }
  for(let n=0;n<land.length;n++)if(land[n]){
    const a=n,b=n+1,c=n+cols,d=c+1
    indices.push(a,c,b,b,c,d)
    if(Math.min(vertices[a*3+1],vertices[d*3+1],vertices[b*3+1],vertices[c*3+1])<.4)wi.push(a,c,b,b,c,d)
    if(!land[a-1])wall(a,c)
    if(!land[b])wall(d,b)
    if(!land[a-cols])wall(b,a)
    if(!land[c])wall(c,d)
  }
  // A seamless, multiscale grain breaks up large surfaces in close views.
  const grain=new Uint8Array(1024*1024*4)
  for(let j=0;j<1024;j++)for(let i=0;i<1024;i++){
    const n=(i+j*1024)*4
    const f=clamp(.37*noise(i,j,1)+.32*noise(i,j,4)+.31*noise(i,j,16))
    grain.set([156+98*f,171+82*f,140+112*f,255],n)
  }
  const texture=new T.DataTexture(grain,1024,1024)
  texture.wrapS=texture.wrapT=T.RepeatWrapping
  texture.magFilter=T.LinearFilter;texture.minFilter=T.LinearMipmapLinearFilter
  texture.anisotropy=8;texture.generateMipmaps=true;texture.needsUpdate=true
  const terrain=mesh(vertices,colors,indices)
  const uv=[]
  for(let i=0;i<vertices.length;i+=3)uv.push(vertices[i]/33,vertices[i+2]/33)
  terrain.geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
  while(weights.length<vertices.length/3)weights.push(0)
  paveVillages(material,terrain.geometry,weights)
  material.map=texture
  material.bumpMap=texture;material.bumpScale=.095
  material.flatShading=false
  terrain.userData.columns=cols
  terrain.name='Aurenfall ground'
  const stream=mesh(water,wc,wi,new T.MeshStandardMaterial({vertexColors:true,roughness:.32,metalness:.12,side:T.DoubleSide}))
  stream.geometry.setAttribute('uv',new T.Float32BufferAttribute(uv.slice(0,water.length/3*2),2))
  stream.material.bumpMap=surface('water');stream.material.bumpScale=.18
  stream.material.roughness=.21
  terrain.castShadow=true
  // Batch repeated shapes so the woods stay inexpensive to orbit.
  const batches={}
  const matrix=new T.Matrix4(),q=new T.Quaternion(),euler=new T.Euler()
  let omit=false
  let clearTowns=true
  function place(kind,x,y,z,w,h,d,color,rx=0,ry=0,rz=0){
    if(clearTowns&&(copper(x,z)>.97||maple(x,z)>.97))return
    if(x>1178&&z<324&&(dist(ridgeLane,x,z)<2.8||
      (x>1210&&x<1224&&[231,253,275].some(center=>Math.abs(z-center)<6))))return
    if(omit || (kind!=='stone' && extension(x,z)>0 && y<78))return
    matrix.compose(new V(x,y,z),q.setFromEuler(euler.set(rx,ry,rz)),new V(w,h,d))
    ;(batches[kind]??=[]).push([matrix.clone(),new C(color)])
  }
  const pick=arr=>arr[Math.floor(rand()*arr.length)]
  const bark=['#5c3a24','#493023','#71472d'],greens=['#617832','#768c3f','#96a04a','#51692f']
  const tones=['#b3321a','#e46b20','#c94c1b','#ec9821','#eaaf31','#cf6018','#963422','#df8020','#a49a38']
  function tree(x,z,s){
    const y=height(x,z),b=pick(bark),t=rand()*6.28
    const local=Math.hypot(x-878,z-130)<103
    const originalSize=s
    if(local&&clearTowns){
      const outer=Math.hypot(x-878,z-130)>32
      s=outer&&t<1.15 ? 2.25+.3*t : t<3.9 ? 1.25+.32*s : 1.05*s
    }
    place('trunk',x,y+4*s,z,.76*s,11*s,.76*s,b,0,t)
    place('moss',x,y+.15,z,3.7*s,.63*s,3*s,pick(greens),0,t)
    for(let j=0;j<3;j++){
      const a=t+j*2.09
      place('moss',x+Math.cos(a)*s,y+.46*s,z+Math.sin(a)*s,1.85*s,.72*s,.69*s,pick(greens),0,-a,-.32)
    }
    const roll=rand()
    const evergreen=local&&(!clearTowns? ![838,855,882,836,843,892,823,854,902].includes(x):roll<.82)
    if(evergreen||(!local&&roll<.15)){
      for(let k=0;k<3;k++)place('pine',x,y+(7+k*4)*s,z,(4.8-k)*s,10*s,(4.8-k)*s,['#293f2d','#43562c','#596a33'][k],0,t+k)
      if(roll<.15)return
    }
    // Consume the same canopy variation draws so distant trees stay in place.
    const replaced=evergreen
    s=originalSize
    const hue=new C(pick(tones))
    for(let j=0;j<5;j++){
      const a=t+j*1.57,rad=j===4?0:3*s,dx=Math.cos(a)*rad,dz=Math.sin(a)*rad
      const cy=y+(j===4?14:9+rand()*3)*s
      if(!replaced&&j<4)place('trunk',x+dx*.46,y+6.5*s,z+dz*.46,.32*s,6*s,.32*s,b,0,-a,-.55)
      const tint=hue.clone().offsetHSL((rand()-.5)*.034,0,j===4?.065:-rand()*.05)
      const w=(3.4+rand())*s,h=(3.5+rand()*2)*s,rx=rand(),rz=rand()
      if(!replaced)place('leaves',x+dx,cy,z+dz,w,h,3.8*s,tint,rx,a,rz)
    }
  }
  const sites=[[865,132,24],[908,456,20],[1149,351,34]]
  const onCliff=(x,z)=>rim(x,z)<84||dist(trail,x,z)<15
  for(let i=0;i<5200;i++){
    const x=578+rand()*658,z=20+rand()*582
    if(!inside(x,z)||dist(road,x,z)<8||dist(river,x,z)<13||sites.some(([a,b,r])=>Math.hypot(x-a,z-b)<r))continue
    const f=woods(x,z)
    if(rand()<f*.98+.013&&!onCliff(x,z)){
      // Keep a window through the canopy at the log beside Copperwood's approach.
      // Consume the same random draws so remote woods keep their original layout.
      omit=extension(x,z)>0||copper(x,z)>.64||maple(x,z)>.64
      if(Math.hypot(x-876,z-158)>13)tree(x,z,.58+rand()*.78)
      omit=false
    }
  }
  for(let i=0;i<12000;i++){
    const x=578+rand()*658,z=20+rand()*582
    if(!inside(x,z)||dist(road,x,z)<4)continue
    const y=height(x,z),r=dist(river,x,z),f=woods(x,z),s=.45+rand()*1.4
    if(r<9||onCliff(x,z))continue
    if(rand()<.02+f*.19+(r<16?.42:0)){
      place('stone',x,y,z,s*1.55,s*1.2,s,'#796f58',.1,rand()*6,.17)
      if(f>.22||r<17)place('moss',x,y+s*.77,z,s*1.25,s*.57,s*.91,pick(greens),.1,rand(),.18)
    }else if(rand()<.018+f*.96){
      place('moss',x,y,z,s*(1.5+f),s*.38,s*(1.2+f),pick(greens),0,rand()*6)
    }
    if(f>.24)for(let j=0;j<3;j++){
      const u=x+rand()*3,v=z+rand()*3
      place('litter',u,height(u,v)+.18,v,.42,.08,.24,pick(tones),0,rand()*6)
    }
  }
  function bridge(x,z,angle,length){
    const plank=(dx,dy,dz,w,h,d,c)=>place('box',x+dx*Math.cos(angle)+dz*Math.sin(angle),dy,z+dz*Math.cos(angle)-dx*Math.sin(angle),w,h,d,c,0,angle)
    for(let i=-length/2;i<=length/2;i++){
      const y=3.2+1.6*(1-(i/(length/2))**2)
      plank(i,y,0,.96,.55,10,pick(['#966539','#ab7743','#bb8853']))
      for(const sign of [-1,1]){
        if(i%4===0)plank(i,y/2,4.6*sign,.65,y+4,.65,'#63432e')
        plank(i,y+1.65,4.6*sign,1.1,.44,.48,'#573820')
      }
    }
  }
  bridge(859,368,.08,32)
  bridge(953,590,.53,32)
  const shapes={trunk:new T.CylinderGeometry(.55,1,1,16),pine:new T.ConeGeometry(1,1,24,4),
    leaves:new T.IcosahedronGeometry(1,2),moss:new T.IcosahedronGeometry(1,1),
    stone:new T.DodecahedronGeometry(1,1),litter:new T.CircleGeometry(1,7).rotateX(-PI/2),box:new T.BoxGeometry()}
  // Sample the rendered triangles so small plants sit flush against the slopes.
  function floorAt(x,z){
    const u=(x-540)/step,v=z/step,i=Math.floor(u),j=Math.floor(v)
    const a=u-i,b=v-j,k=i+j*cols,H=n=>vertices[n*3+1]
    return a+b<=1 ? H(k)*(1-a-b)+H(k+1)*a+H(k+cols)*b :
      H(k+cols+1)*(a+b-1)+H(k+1)*(1-b)+H(k+cols)*(1-a)
  }
  // Fronds, scalloped leaves and plumes are built once, then instanced in colonies.
  function herb(build){
    const pos=[],rgb=[]
    function face(a,b,c,tone){
      for(const p of [a,b,c]){pos.push(...p);rgb.push(...tone.toArray())}
    }
    function fan(angle){
      return (r,h,w=0)=>[Math.cos(angle)*r-Math.sin(angle)*w,h,Math.sin(angle)*r+Math.cos(angle)*w]
    }
    build(face,fan)
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
    g.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
    g.computeVertexNormals()
    return g
  }
  shapes.fern=herb((face,fan)=>{
    for(let j=0;j<8;j++){
      const p=fan(j*2.4),reach=.75+rand()*.6,rise=.6+rand()*.5
      const arch=t=>rise*(2.8*t-2.2*t*t)-.06
      const leaf=new C(pick(['#87ae43','#638a32','#9cb547','#51792f']))
      for(let k=0;k<8;k++){
        const a=k/8,b=(k+1)/8,base=p(a*reach,arch(a)),tip=p(b*reach,arch(b))
        face(base,p(a*reach,arch(a),.045),tip,leaf)
        face(p(a*reach,arch(a),.045),p(b*reach,arch(b),.045),tip,leaf)
        if(k>0)for(const side of [-1,1]){
          const w=.29*Math.sin(PI*a)
          const ridge=p((a+.056)*reach,arch(a)+.091,side*w*.52)
          const end=p((b+.041)*reach,arch(a)+.046,side*w)
          const light=leaf.clone().multiplyScalar(.78+a*.58)
          face(base,ridge,tip,light)
          face(base,end,ridge,leaf)
          face(ridge,end,tip,light)
          face(base,p(a*reach+.015,arch(a)+.015),end,new C('#b7c964'))
        }
      }
    }
  })
  shapes.heuchera=herb((face,fan)=>{
    for(let j=0;j<11;j++){
      const p=fan(j*2.4),h=.32+j*.042,r=.62-j*.044
      const center=p(r,h),shade=new C(pick(['#99344c','#a95839','#753052','#cc6241']))
      face(p(0,-.07),p(r,h,.04),center,shade)
      const edge=k=>{
        const a=k*PI/7,d=k%2?.32:.24
        return p(r+Math.cos(a)*d,h+d*(.35*Math.cos(a)-.2),d*Math.sin(a))
      }
      for(let k=0;k<14;k++)face(center,edge(k),edge(k+1),shade.clone().multiplyScalar(k%2?.85:1.24))
    }
  })
  shapes.grass=herb((face,fan)=>{
    for(let j=0;j<32;j++){
      const p=fan(j*2.4),r=.45+rand()*.8,h=.55+rand()*.85
      const blade=new C(pick(['#909142','#b9a14a','#878034','#c4ac59']))
      const mid=p(r*.38,h),side=p(r*.38,h,.085)
      face(p(0,-.12),mid,side,blade)
      face(p(0,-.12),p(0,-.12,.1),side,blade)
      face(mid,side,p(r,h*.52),blade)
      if(j<9){
        const tip=h+1.05,color=new C(pick(['#f6ddaf','#e4c185','#bc8e62']))
        face(p(0,0),p(.07,0,.025),p(r*.67,tip),blade)
        for(const side of [-1,1]){
          const l=p(.55*r,tip-.42),m=p(.69*r,tip-.12,side*.083),u=p(.82*r,tip+.19)
          face(l,m,u,color);face(l,p(.69*r+.08*side,tip-.12),u,color)
          for(let k=0;k<11;k++){
            const t=k/11,a=tip-.42+t*.56,b=(.55+.25*t)*r
            const spread=side*(.047+.096*Math.sin(t*PI))
            face(p(b,a),p(b+.017,a+.03),p(b+.09,a+.16,spread),color)
          }
        }
      }
    }
  })
  shapes.cap=new T.SphereGeometry(1,24,10,0,2*PI,0,PI*.56)
  shapes.log=new T.CylinderGeometry(1,1,1,32)
  shapes.endgrain=shapes.log
  shapes.bloom=new T.SphereGeometry(1,16,6)
  const petals=shapes.bloom.attributes.position
  for(let i=0;i<petals.count;i++){
    const r=i%2?1:.67
    petals.setXYZ(i,petals.getX(i)*r,petals.getY(i)*r,petals.getZ(i)*r)
  }
  shapes.bloom.computeVertexNormals()
  function mushrooms(x,z,s){
    const color=pick(['#cb4725','#ec8a27','#cf5c22'])
    for(let i=0;i<6;i++){
      const a=i*2.4,u=x+Math.cos(a)*i*.31,v=z+Math.sin(a)*i*.31
      const h=s*(.46+rand()*.54),y=floorAt(u,v)
      place('trunk',u,y+h*.34,v,h*.15,h*.84,h*.15,'#f6e1b7')
      place('cap',u,y+h*.7,v,.55*h,h*.5,.55*h,color,0,a,.14)
      for(let j=0;j<9;j++){
        const t=j*2.4,r=.39*h*Math.sqrt(j/9)
        const dx=r*Math.sin(t),dz=r*Math.cos(t),dy=.5*h*Math.sqrt(1-(r/(.55*h))**2)
        const offset=new V(dx,dy,dz).applyEuler(new T.Euler(0,a,.14))
        place('bloom',u+offset.x,y+.7*h+offset.y,v+offset.z,.061*h,.029*h,.061*h,'#ffe3ad')
      }
    }
  }
  function mums(x,z,s){
    const y=floorAt(x,z),hue=pick(['#ffbb19','#e35a24','#f1dbab','#b72343'])
    place('moss',x,y+.25*s,z,s,.62*s,s,'#526326')
    for(let k=0;k<16;k++){
      const a=k*2.4,r=Math.sqrt(k/16)*s*.91
      const u=x+r*Math.cos(a),v=z+r*Math.sin(a),b=y+s*(1-.028*k)
      place('bloom',u,b,v,.265*s,.22*s,.265*s,hue)
      place('bloom',u,b+.17*s,v,.15*s,.1*s,.15*s,'#ffbd39')
    }
  }
  function plant(kind,x,z,s){
    if(!inside(x,z)||dist(road,x,z)<4.8||dist(river,x,z)<12||onCliff(x,z))return
    if(kind==='mums')return mums(x,z,s)
    if(kind==='caps')return mushrooms(x,z,s)
    place(kind,x,floorAt(x,z),z,s,s,s,new C().setScalar(.77+rand()*.4),0,rand()*6)
  }
  for(let i=0;i<2350;i++){
    const x=600+rand()*630,z=28+rand()*553
    if(!inside(x,z)||sites.some(([a,b,r])=>Math.hypot(x-a,z-b)<r*.73))continue
    const forest=woods(x,z)>.31
    const kind=pick(forest?['fern','fern','fern','fern','heuchera','caps']:
      ['grass','grass','grass','grass','mums','heuchera'])
    const count={grass:12,fern:4,heuchera:3,mums:3,caps:1}[kind]
    for(let j=0;j<count;j++){
      const a=j*2.4,r=Math.sqrt(j)*(kind==='grass'?2.1:1.9)
      plant(kind,x+Math.sin(a)*r,z+Math.cos(a)*r,.72+rand()*.8)
    }
  }
  function log(x,z,angle,length){
    const axis=new V(Math.cos(angle),0,Math.sin(angle)).multiplyScalar(length/2)
    const end=sign=>new V(x+sign*axis.x,floorAt(x+sign*axis.x,z+sign*axis.z)+.53,z+sign*axis.z)
    const a=end(-1),b=end(1),dir=b.clone().sub(a).normalize()
    const rotation=new T.Quaternion().setFromUnitVectors(new V(0,1,0),dir)
    function segment(p,r,len,color){
      const m=new T.Matrix4().compose(p,rotation,new V(r,len,r))
      const kind=len<.1?'endgrain':'log'
      ;(batches[kind]??=[]).push([m,new C(color)])
    }
    segment(a.clone().lerp(b,.5),.82,a.distanceTo(b),'#593625')
    for(const sign of [-1,1]){
      const p=sign>0?b:a
      segment(p,.65,.05,'#d19753')
      segment(p.clone().addScaledVector(dir,.034*sign),.4,.033,'#a56836')
    }
    for(let i=0;i<9;i++){
      const p=a.clone().lerp(b,.12+rand()*.7)
      place('moss',p.x,p.y+.66,p.z,.87,.31,.56,pick(greens),0,-angle)
    }
    place('trunk',x,(a.y+b.y)/2+.92,z,.22,1.55,.22,'#573325',.35,angle,.53)
    mushrooms(x-.7,z+1.55,1.12)
    for(const side of [-1,1])plant('fern',x+side*3.3,z+1.6,1.33)
  }
  for(const spot of [[876,154,-.36,11],[806,163,.23,10],[956,141,-.4,12],[1020,171,.6,9],
    [756,231,-.3,10],[920,270,.7,11],[1086,127,.4,9],[790,90,-.26,12],[1180,445,.18,11]])log(...spot)
  for(let j=0;j<12;j++){
    plant(j%3?'fern':'heuchera',873+rand()*11,156+rand()*5,1.1)
    plant('grass',979+rand()*10,448+rand()*9,1.22)
    if(j%3===0)plant('mums',977+rand()*6,455+rand()*3,1.12)
  }
  // Exposed strata along the face, keeping the northern switchbacks clear.
  for(let i=0;i<190;i++){
    const t=rand()*2*PI,r=60+rand()*10,x=1149+Math.cos(t)*r,z=351+Math.sin(t)*r/1.16
    if(dist(trail,x,z)<15)continue
    const h=floorAt(x,z),s=3+rand()*5
    place('stone',x,h*.58,z,s,Math.min(78-h*.58,Math.max(6,h*.55)),s*.92,pick(['#766452','#88745e','#776f64','#a18c72']),.05,t,.06)
  }

  // Widely separated trees at the foot of the wall and on the outer summit.
  const savedSeed=seed
  seed=431
  // Match the exposed rock columns along the new faces, below the crest.
  for(let z=200;z<433;z+=4)for(let x=1090;x<1230;x+=4){
    const u=x+rand()*3,v=z+rand()*3,h=floorAt(u,v)
    if(!inside(u,v)||extension(u,v)===0||dist(trail,u,v)<12||h<39||h>74)continue
    const w=3+rand()*3
    const tint=pick(['#766452','#88745e','#776f64','#a18c72']),angle=rand()*PI
    if(v<320&&u<1201){
      // Short, embedded ledges follow the cut instead of piercing it with tall columns.
      place('stone',u,h-1.6,v,w*.68,2.2,w*.86,tint,.04,angle,.04)
    }else place('stone',u,h*.63,v,w,h*.43,w*.92,tint,.04,angle,.04)
  }
  seed=431
  for(const [x,z,size] of [
    [1098,255,.68],[1080,275,.56],[1078,295,.78],[1082,315,.59],
    [1074,335,.73],[1076,355,.55],[1160,340,.58],[1175,342,.66],[1166,376,.78],[1184,385,.77]
  ])tree(x,z,size)
  // Keep the garden within the grass island between the footpaths.
  seed=5383
  for(const [x,z] of [[1132,354],[1137,356],[1132,361],[1137,365],[1132,369],
    [1162,364],[1173,366],[1167,342],[1212,239],[1215,261],[1212,282]]){
    for(let i=0;i<13;i++){
      const a=i*2.4,r=Math.sqrt(i)*.83
      const u=x+r*Math.cos(a),v=z+r*Math.sin(a),s=.67+rand()*.58
      if(dist(lanes,u,v)<3||dist(ridgeLane,u,v)<3||dist(road,u,v)<5)continue
      if(i%5===0)mums(u,v,s)
      else place(pick(['fern','grass','heuchera','fern']),u,floorAt(u,v),v,s,s,s,'#ffffff',0,a)
    }
  }
  clearTowns=false
  for(const [x,z,s] of [[838,115,.76],[855,105,.69],[866,104,.55],[882,105,.69],
    [899,105,.9],[892,147,.69],[858,143,.52],[854,148,.52],[836,140,.56],
    [884,481,.83],[937,438,.64],[883,441,.7]])tree(x,z,s)
  for(const [x,z] of [[852,128],[871,114],[884,127],[857,141],[868,144],
    [884,457],[895,441],[917,437],[930,460],[899,476],[925,478]]){
    for(let j=0;j<7;j++){
      const u=x+Math.cos(j*2.4)*1.58,v=z+Math.sin(j*2.4)*1.25
      if(j%3===0)mums(u,v,.83)
      else place(x<880?'fern':'heuchera',u,floorAt(u,v),v,1,1,1,'#ffffff',0,j)
    }
  }
  seed=savedSeed

  // Tufts grow along the damp side of rocks and trunks, below the canopy.
  for(const [m,color] of batches.moss){
    const p=new V(),scale=new V()
    m.decompose(p,new T.Quaternion(),scale)
    for(let j=0;j<5;j++){
      const angle=rand()*PI*2,size=.12+rand()*.22
      place('tuft',p.x+Math.cos(angle)*scale.z*.46,p.y+scale.y*.66,p.z+Math.sin(angle)*scale.z*.46,
        size*1.4,size,size,color.clone().offsetHSL(0,.07,rand()*.12))
    }
  }
  // Separate seed keeps the existing woodland, roads and villages fixed.
  const scatter=detailRandom(3117),meadowGrass=[]
  for(let j=0;j<24000;j++){
    const x=580+scatter()*660,z=20+scatter()*590
    if(!inside(x,z)||dist(road,x,z)<4.8||dist(river,x,z)<10||dist(lanes,x,z)<3||
       dist(streets,x,z)<3||dist(ridgeLane,x,z)<3||copper(x,z)>.7||maple(x,z)>.7||extension(x,z)>.5)continue
    const y=floorAt(x,z)
    if(y<1||Math.abs(floorAt(x+.6,z)-y)>.4)continue
    const wild=woods(x,z),tint=new C(wild>.35?'#879841':'#c1ae61').multiplyScalar(.7+scatter()*.68)
    meadowGrass.push([x,y,z,1.5+scatter()*2.7,.43+scatter()*.93,tint])
  }
  for(const [matrix,color] of batches.moss){
    const e=matrix.elements,x=e[12],z=e[14]
    for(let i=0;i<3;i++){
      const a=scatter()*6.28,u=x+Math.sin(a)*1.3,v=z+Math.cos(a)*1.3
      meadowGrass.push([u,floorAt(u,v),v,1.2+scatter()*1.35,.4+scatter()*.64,color])
    }
  }
  // Fine litter and grit settle at the edge of the paths.
  shapes.grit=new T.IcosahedronGeometry(1,0)
  clearTowns=false
  for(let j=0;j<43000;j++){
    const x=600+scatter()*630,z=20+scatter()*580
    if(!inside(x,z)||dist(river,x,z)<9)continue
    const d=Math.min(dist(road,x,z),dist(streets,x,z)+1,dist(lanes,x,z)+1)
    if(d>6||d<2.1||floorAt(x,z)<1)continue
    for(let i=0;i<5;i++){
      const u=x+scatter()*1.5,v=z+scatter()*1.5,y=floorAt(u,v),r=.04+scatter()*.13
      if(i<3)place('grit',u,y,v,r,r*.65,r*.85,'#988264',0,i)
      else place('litter',u,y+.047,v,r*1.8,.04,r,tones[Math.floor(scatter()*8)],.13,i*1.37)
    }
  }
  for(const [m] of batches.log){
    const e=m.elements
    for(let i=0;i<64;i++){
      const t=scatter()-.5,u=e[12]+t*e[4]+(scatter()-.5)*3.6,v=e[14]+t*e[6]+(scatter()-.5)*3.6
      meadowGrass.push([u,floorAt(u,v),v,.52+scatter()*.88,.24+scatter()*.47,new C('#8e9847')])
    }
  }
  // Match the 8 by 16 brick pattern over each six-unit square of the terrain.
  // Only the immediate neighborhood needs individual rounded brick edges.
  shapes.brick=easedBox(.052,2)
  const firedClay=['#b95a31','#a34629','#c36232','#b24723','#d07742','#a44d2a']
  const brickRandom=detailRandom(494)
  for(const [left,right,top,bottom] of [[814,926,87,170],[876,952,404,503]]){
    for(let row=Math.floor(top/.375);row<bottom/.375;row++){
      const z=(row+.5)*.375
      for(let col=Math.floor(left/.75);col<right/.75;col++){
        const x=(col+(row%2?.5:0))*.75
        const edge=dist(streets,x,z)
        if(edge>2.34||floorAt(x,z)<1)continue
        const y=floorAt(x,z),dx=floorAt(x+.37,z)-floorAt(x-.37,z),dz=floorAt(x,z+.18)-floorAt(x,z-.18)
        if(Math.abs(dx)+Math.abs(dz)>.2)continue
        const c=firedClay[Math.floor(brickRandom()*firedClay.length)]
        place('brick',x,y-.048+brickRandom()*.017,z,.726,.134,.353,c,
          -Math.atan2(dz,.36),.012*(brickRandom()-.5),Math.atan2(dx,.74))
      }
    }
  }
  // Broken lines of flagstones guide the eye through the three settlements.
  // Keep the middle clear and let grass and flowers reclaim the margins.
  shapes.paver=easedBox(.086)
  shapes.sedge=herb((face,fan)=>{
    for(let j=0;j<24;j++){
      const p=fan(j*2.4),h=.28+.62*scatter(),r=.15+scatter()*.52,w=.046+scatter()*.08
      const root=p(r*.1,-.08),tip=p(r,h),left=p(.46*r,h*.63,-w),right=p(.44*r,h*.63,w)
      const vein=p(.36*r,h*.64),tone=new C(['#b5b94f','#819840','#9baf46','#637c32'][j%4])
      face(root,left,vein,tone.clone().multiplyScalar(.62))
      face(root,vein,right,tone.clone().multiplyScalar(.4))
      face(vein,left,tip,tone.clone().multiplyScalar(1.3))
      face(right,vein,tip,tone)
    }
  })
  const stoneCenters=new Set()
  const chips=detailRandom(912)
  shapes.chip=new T.DodecahedronGeometry(1)
  function cobbles(points,palette,coverage){
    const path=curve(points),count=Math.ceil(path.getLength()/1.18)
    for(let j=0;j<count;j++){
      const t=(j+.5)/count,p=path.getPointAt(t),dir=path.getTangentAt(t)
      const a=Math.atan2(dir.x,dir.z)
      for(let i=-1;i<=1;i++){
        const offset=i*1.35+(scatter()-.5)*.17,advance=(scatter()-.5)*.28
        const x=p.x+offset*dir.z+advance*dir.x,z=p.z-offset*dir.x+advance*dir.z
        const key=Math.round(x)+2048*Math.round(z)
        if(stoneCenters.has(key)||dist(streets,x,z)<4)continue
        if(scatter()>coverage-(i?.14:0)){
          if(i&&chips()<.51)place('sedge',x,floorAt(x,z),z,.47,.54,.47,'#ffffff',0,j)
          else for(let k=0;k<3;k++){
            const u=x+chips()-.5,v=z+chips()-.5,r=.08+chips()*.22
            place('chip',u,floorAt(u,v)+.02,v,r,.075,r*.72,palette[k],0,j+k)
          }
          continue
        }
        stoneCenters.add(key)
        const y=floorAt(x,z)
        if(Math.abs(y-floorAt(x+1,z))>.26||Math.abs(y-floorAt(x,z+1))>.26)continue
        place('paver',x,y-.06+scatter()*.083,z,.91+scatter()*.41,.29,.67+scatter()*.36,
          palette[Math.floor(scatter()*palette.length)],(scatter()-.5)*.14,a+(scatter()-.5)*.48,(scatter()-.5)*.13)
      }
      for(const s of [-1,1]){
        if(scatter()<(p.z<180 ? .6 : .34))continue
        const d=(1.98+scatter()*1.34)*s
        const x=p.x+dir.z*d,z=p.z-dir.x*d,y=floorAt(x,z)
        if(dist(streets,x,z)<2.22)continue
        const r=.44+scatter()*.94
        place('sedge',x,y,z,r,r,r,'#ffffff',0,j)
        for(let n=0;n<7;n++){
          const u=x+chips()*2-1,v=z+chips()*2-1
          meadowGrass.push([u,floorAt(u,v),v,.9+chips(),.32+chips()*.38,new C('#a8ad4b')])
        }
        if(scatter()<.22){
          for(let k=0;k<3;k++){
            const u=x+scatter()*.64-.32,v=z+scatter()*.64-.32,b=floorAt(u,v),h=.56+scatter()*.94
            place('trunk',u,b+h*.48,v,.025,h,.025,'#647329')
            for(let n=0;n<6;n++){
              const w=.14-.012*n
              place('bloom',u+.07*Math.sin(n*2.4),b+h*(.58+n*.085),v+.07*Math.cos(n*2.4),w,w,w,
                ['#d05219','#f18a1c','#ffba36'][k])
            }
          }
        }
        for(let k=0;k<3;k++){
          const u=x+scatter()*1.9-.95,v=z+scatter()*1.9-.95
          place('litter',u,floorAt(u,v)+.059,v,.17,.04,.105,tones[Math.floor(scatter()*7)],.19,k*2.4)
        }
      }
    }
  }
  const limestone=['#b2522b','#bc6437','#cb7542','#a44525','#aa502b']
  const fieldstone=['#a74922','#ab562b','#bc6534','#984122']
  for(const route of villageRoads)cobbles(route,route[0][1]<200?fieldstone:limestone,.84)
  cobbles([[1149,331],[1149,341],[1144,349],[1144,373],[1144,381]],limestone,.83)
  cobbles([[1150,343],[1157,347],[1177,355],[1182,355]],limestone,.89)
  cobbles([[1144,375],[1129,374],[1126,360],[1127,345],[1145,344]],limestone,.71)
  cobbles([[856,127],[865,124],[880,124],[891,123]],fieldstone,.61)
  cobbles([[866,136],[881,136],[890,135],[904,135],[914,134],[917,130]],fieldstone,.62)
  cobbles([[896,442],[907,442],[920,442],[924,453],[927,465]],limestone,.82)
  cobbles([[892,457],[902,457],[905,462],[908,470],[913,473]],limestone,.7)
  // Leave a view over the market canopy to the keep from the village green.
  for(const [x,z,r] of [[1137,347,1],[1139,369,.81],[1174,366,.78],[896,451,.79],[928,444,.83]]){
    const y=floorAt(x,z)
    place('trunk',x,y+4.3*r,z,.59*r,9*r,.59*r,'#66422a')
    for(let i=0;i<9;i++){
      const a=i*2.4,reach=(i<6?3:1.4)*r,u=Math.sin(a)*reach,v=Math.cos(a)*reach
      const rise=(i<6?4:6)*r
      const rotation=new T.Quaternion().setFromUnitVectors(new V(0,1,0),new V(u,rise,v).normalize())
      const branch=new T.Matrix4().compose(new V(x+u/2,y+4.5*r+rise/2,z+v/2),rotation,new V(.22*r,Math.hypot(reach,rise),.22*r))
      batches.trunk.push([branch,new C('#563522')])
      place('leaves',x+u,y+4.5*r+rise+chips()*1.4,z+v,r*3.2,r*2.86,r*3.35,
        ['#973320','#c54819','#ab271c','#df6219'][i%4],chips(),a,.3)
    }
  }
  for(const [x,z,s] of [[884,415,.66],[921,425,.58],[934,430,.62],[932,492,.88],[912,502,.62],
    [812,119,1.07],[823,137,.68],[845,109,.64],[843,92,1.17],
    [864,83,.88],[884,91,.82],[902,98,1.4],[822,157,1.08],[845,160,.62],[862,161,.63],
    [892,157,.79],[903,141,.83],[894,422,.56],[937,413,.9],[944,476,.7],[909,495,.61],[949,451,.74],[965,427,.96],[939,400,.92],[897,395,1.11],[916,399,.71],[889,490,.89],[961,452,.83],[943,500,.97]]){
    tree(x,z,s)
  }
  // Wind-swept leaves gather beside the kerb, leaving the centre visible.
  for(let i=0;i<5400;i++){
    const x=816+chips()*100,z=88+chips()*79,d=dist(streets,x,z)
    if(d<1.63||d>3.76)continue
    for(let k=0;k<3;k++){
      const u=x+chips()-.5,v=z+chips()-.5
      place('litter',u,floorAt(u,v)+.043,v,.108+chips()*.12,.035,.09,
        ['#bc5d21','#b4822e','#7c381b','#a9401b'][Math.floor(chips()*4)],.12,chips()*6)
    }
  }
  addFoliage(scene,batches,meadowGrass)
  shapes.tuft=new T.IcosahedronGeometry(1,0)
  // Scalloped boughs with uneven, drooping tips.
  const needles=shapes.pine.attributes.position
  for(let i=0;i<needles.count;i++){
    const x=needles.getX(i),z=needles.getZ(i),y=needles.getY(i)
    const a=Math.atan2(x,z),tip=Math.cos(12*a)*.09+.04*Math.sin(5*a)
    needles.setXYZ(i,x*(1+tip),y-tip*(.5-y)*.61,z*(1+tip))
  }
  shapes.pine.computeVertexNormals()
  const rocks=shapes.stone.attributes.position
  for(let i=0;i<rocks.count;i++){
    const x=rocks.getX(i),y=rocks.getY(i),z=rocks.getZ(i),r=1+.088*Math.sin(11*x+5*z-7*y)
    rocks.setXYZ(i,r*x,r*y,r*z)
  }
  shapes.stone.computeVertexNormals()
  const geo=shapes.leaves,attr=geo.attributes.position,tints=[]
  for(let i=0;i<attr.count;i++){
    const x=attr.getX(i),y=attr.getY(i),z=attr.getZ(i)
    const a=.89+.19*Math.sin(x*32+y*71+z*47)
    attr.setXYZ(i,x*a,y*a,z*a)
    const light=.84+.18*y+.11*rand()
    tints.push(light,light,light)
  }
  geo.setAttribute('color',new T.Float32BufferAttribute(tints,3))
  const closeShapes={
    trunk:ridgedTimber(.55),log:ridgedTimber(1),stone:new T.DodecahedronGeometry(1,5),
    moss:new T.IcosahedronGeometry(1,4),tuft:new T.IcosahedronGeometry(1,2),
    cap:new T.SphereGeometry(1,96,42,0,2*PI,0,PI*.56),paver:easedBox(.086,4),
    bloom:gardenBloom(),leaves:new T.IcosahedronGeometry(1,5)
  }
  for(const kind of ['stone','moss','leaves']){
    const p=closeShapes[kind].attributes.position
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=p.getZ(i)
      const r=
        kind==='leaves'? .89+.13*Math.sin(12*x+8*y+4*z)+.066*Math.cos(25*z-9*y):
        1+.088*Math.sin(11*x+5*z-7*y)+.044*Math.sin(29*z-13*x)
      p.setXYZ(i,r*x,r*y,r*z)
    }
    if(kind==='leaves'){
      const tint=[]
      for(let i=0;i<p.count;i++){
        const light=.9+.18*p.getY(i)+.06*Math.sin(37*p.getX(i)+13*p.getZ(i))
        tint.push(light,light,light)
      }
      closeShapes.leaves.setAttribute('color',new T.Float32BufferAttribute(tint,3))
    }
    closeShapes[kind].computeVertexNormals()
  }
  for(const [kind,items] of Object.entries(batches)){
    const map=['heuchera','bloom','moss'].includes(kind)?surface('leaf'):kind==='brick'||kind==='paver'?surface('stone'):kind==='endgrain'?surface('rings'):kind==='box'?surface('wood'):['log','trunk'].includes(kind)?surface('bark'):
      ['leaves','pine','grass','fern','tuft'].includes(kind)?surface('needles'):texture
    const g=shapes[kind]
    if(!g.attributes.uv){
      const p=g.attributes.position,uv=[]
      for(let i=0;i<p.count;i++)uv.push(p.getX(i)+p.getZ(i),p.getY(i))
      g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
    }
    const relief=['brick','paver','stone','log','trunk','moss','cap','fern','heuchera','pine','leaves'].includes(kind)
    const mat=new T.MeshStandardMaterial({roughness:kind==='cap'?.45:.96,map,
      bumpMap:relief?map:null,bumpScale:['fern','heuchera','pine','leaves'].includes(kind)?.037:.136,side:T.DoubleSide,vertexColors:!!g.attributes.color})
    if(kind==='leaves'||kind==='pine')mat.color.setScalar(.67)
    // Cull off-camera woodland by tile instead of drawing every tree on every orbit.
    const size=kind==='brick'?12:closeShapes[kind]?38:92
    const tiles=new Map()
    for(const item of items){
      const e=item[0].elements,key=Math.floor(e[12]/size)*100+Math.floor(e[14]/size)
      if(!tiles.has(key))tiles.set(key,[])
      tiles.get(key).push(item)
    }
    for(const tile of tiles.values()){
      const group=new T.InstancedMesh(g,mat,tile.length)
      tile.forEach(([m,color],i)=>{group.setMatrixAt(i,m);group.setColorAt(i,color)})
      group.name=kind
      if(kind==='brick'){group.userData.detailRange=26;group.computeBoundingSphere()}
      fineMesh(group,closeShapes[kind],kind==='leaves'?19:25)
      group.castShadow=['leaves','pine','trunk','box','stone','log','paver','sedge'].includes(kind);group.receiveShadow=true
      scene.add(group)
    }
  }
  return height
}
