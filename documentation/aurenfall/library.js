// The library is built in place. Local heights start at the pine's roots.
function buildLibrary(world){
  const T=THREE,V=T.Vector3,pi=Math.PI
  const tree=new T.Group(),shapes={box:new T.BoxGeometry(),pole:new T.CylinderGeometry(1,1,1,40),
    trunk:new T.CylinderGeometry(.59,1,1,48),crown:new T.ConeGeometry(1,1,40),orb:new T.IcosahedronGeometry(1,2)}
  tree.position.set(913,23,128);world.add(tree)
  tree.name='Copperwood library'
  let seed=187
  const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
  const pick=a=>a[Math.floor(random()*a.length)]
  const oak='#9b5931',dark='#4a271a',edge='#c58643',brass='#e6ac48',pine='#214c3e'
  const batches={},lights=[]
  function piece(kind,x,y,z,w,h,d,c,angle=0,roll=0){
    if(kind==='box'&&Math.max(w,h,d)>.9)kind='timber'
    const q=angle instanceof T.Quaternion?angle:new T.Quaternion().setFromEuler(new T.Euler(0,angle,roll,'YXZ'))
    const matrix=new T.Matrix4().compose(new V(x,y,z),q,new V(w,h,d))
    ;(batches[kind]??=[]).push([matrix,new T.Color(c)])
  }
  const box=(...a)=>piece('box',...a),pole=(...a)=>piece('pole',...a)
  function beam(a,b,r,c){
    const u=new V(...a),v=new V(...b),axis=v.clone().sub(u),mid=u.lerp(v,.5)
    pole(mid.x,mid.y,mid.z,r,axis.length(),r,c,new T.Quaternion().setFromUnitVectors(new V(0,1,0),axis.normalize()))
  }
  function light(x,y,z,color,power,reach){
    const l=new T.PointLight(color,power,reach,1.65)
    l.position.set(x,y,z);tree.add(l);lights.push(l)
  }
  shapes.timber=easedBox(.018)
  shapes.glow=shapes.orb
  shapes.pane=shapes.box
  piece('trunk',0,22,0,3.22,46,3.22,'#673b24')
  for(let i=0;i<16;i++){
    const a=i*pi/8,s=Math.sin(a),c=Math.cos(a)
    beam([3.2*s,0,3.2*c],[1.86*s,41,1.86*c],.14,pick([dark,oak,'#60311f']))
    const root=s>.55?2.65:4.6
    beam([2*s,2.7,2*c],[root*s,-.25,root*c],.43,'#54301b')
  }
  for(let i=0;i<5;i++){
    const r=12-i*1.65
    piece('crown',0,39+i*4.42,0,r,15,r,['#14392c','#1b4834','#27573b','#35633c','#466d43'][i],i)
    for(let j=0;j<11;j++){
      const a=j*.571+i
      piece('crown',Math.sin(a)*r*.72,35+i*4.45,Math.cos(a)*r*.72,r*.31,6,r*.31,i%2?'#26543b':'#204833',a)
    }
  }
  // Two complete turns to the deck, finishing on the right of the trunk.
  const polar=(a,y,r)=>[Math.sin(a)*r,y,Math.cos(a)*r]
  const steps=96,turn=4*pi/steps
  for(let i=0;i<steps;i++){
    const a=pi/2+i*turn,y=(i+1)*18/steps
    box(...polar(a,y-.115,4.06),.79,.23,2.92,pick([oak,'#a15d32','#b37443']),a)
    beam(polar(a,y+1,5.39),polar(a+turn,y+1.19,5.39),.077,edge)
    if(i%3===0){
      pole(...polar(a,y+.46,5.39),.088,1.2,.088,dark)
      beam(polar(a,y-1.6,2.51),polar(a,y-.22,5.12),.115,dark)
      piece('glow',...polar(a,y+1.13,5.39),.074,.09,.074,'#ffe780')
    }
    if(i%12===4)light(...polar(a,y+1.38,4.38),0xffc84b,4.6,4.8)
  }
  for(const sign of [-1,1]){
    beam([sign*1.6,8,-1],[sign*6.55,17.6,-11],.55,dark)
    beam([sign*2,10,-1],[sign*6.7,17.6,-3.2],.42,oak)
    box(sign*6.7,17.62,-7, .46,.66,14.6,dark)
    for(let j=0;j<8;j++)pole(sign*7,18.6,-j*2,.09,1.26,.09,oak)
    box(sign*7,19.25,-7,.15,.16,14.3,edge)
  }
  for(let j=0;j<27;j++)box(0,17.83,-14+j*.4,14.25,.33,.39,pick([oak,'#88512d','#a56136']))
  for(const sign of [-1,1]){
    box(sign*5.12,17.82,-1.66,4,.33,3.55,oak)
    if(sign===1)continue
    box(-5.1,19.2,0,4,.15,.15,edge)
    for(const x of [-5,-3.25])pole(x,18.61,0,.09,1.3,.09,dark)
  }
  // Log walls, a shuttered front, open reading-room door and a pitched roof.
  for(let j=0;j<15;j++){
    const y=18.22+j*.424,c=j%2?'#8c4c29':'#78432a'
    box(0,y,-13,12.3,.416,.38,c)
    for(const s of [-1,1]){
      box(s*6,y,-8.5,.4,.416,9.53,c)
      box(s*3.58,y,-4,5.08,.416,.38,c)
    }
    if(j>=8)box(0,y,-4,2.1,.416,.38,c)
  }
  for(const s of [-1,1]){
    for(const z of [-12.87,-4.04])box(s*5.89,21.25,z,.49,6.68,.56,dark)
    box(s*3.41,26.15,-8.5,7.94,.46,11.72,pine,0,-s*.53)
    for(let j=0;j<8;j++)box(s*(.22+j*.9),28.28-j*.526,-8.5,.15,.16,11.8,'#42664a')
    for(const z of [-13.25,-3.78])beam([0,28.1,z],[s*6.7,24.05,z],.23,dark)
    for(const x of [-3.52,3.52]){
      const z=s>0?-3.77:-13.24
      box(x,21,z,2.55,3.28,.22,dark)
      for(const k of [-1,1])for(const j of [-1,1])piece('pane',x+.54*k,21+j*.69,z+s*.13,.92,1.21,.1,'#ffbc58')
      box(x,19.35,z,2.99,.24,.78,edge)
    }
    box(s*1.03,19.76,-3.75,.23,3.54,.42,dark)
  }
  for(let i=0;i<10;i++)for(const z of [-13,-4])box(0,24.48+i*.36,z,12-i*1.25,.37,.4,oak)
  for(const z of [-5,-8.5,-12]){
    box(0,24.16,z,12.2,.45,.49,dark)
    for(const s of [-1,1])beam([5.83*s,22.15,z],[3.86*s,24.17,z],.21,dark)
  }
  box(0,21.88,-3.64,3.53,1.13,.31,dark)
  for(const s of [-1,1]){
    box(.43*s,21.92,-3.44,.85,.57,.09,brass,0,s*.18)
    box(.43*s,21.99,-3.38,.77,.47,.09,'#ffedbc',0,s*.18)
    light(s*3.5,21,-3,0xffb648,6,5)
  }
  // Reading room. Books are instanced by shape, including the gilded spine bands.
  // The Copperwood alphabet is drawn on a small set of reusable gold foil labels.
  const materials={timber:finish('wood'),trunk:finish('bark',true),pole:finish('wood',true)}
  const signs=['M12 30 L32 6 L52 30 L32 54 Z M32 6 V63','M10 10 L32 36 L54 10 M32 36 V62 M16 44 H48',
    'M14 8 V56 L50 28 Z M50 8 V56','M10 48 L32 12 L54 48 M12 30 H52 M32 30 V62',
    'M12 15 L51 50 M51 15 L12 50 M32 4 V62','M12 56 V10 L50 36 Z M32 22 V62']
  for(let i=0;i<12;i++){
    const label=document.createElement('canvas')
    label.width=64;label.height=224
    const ink=label.getContext('2d')
    ink.lineWidth=5;ink.strokeStyle='#ffda87'
    for(let j=0;j<3;j++){
      ink.stroke(new Path2D(signs[Math.floor(random()*signs.length)]))
      ink.translate(0,76)
    }
    const map=new T.CanvasTexture(label)
    map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
    shapes['title'+i]=new T.PlaneGeometry()
    materials['title'+i]=new T.MeshBasicMaterial({map,transparent:true,depthWrite:false})
  }
  const covers=['#68271e','#324b37','#762736','#213844','#a25b26','#52302c','#624921','#843a1e','#473539']
  function shelf(x,z,a,w){
    function block(dx,y,dz,width,h,d,c){
      box(x+dx*Math.cos(a)+dz*Math.sin(a),y,z-dx*Math.sin(a)+dz*Math.cos(a),width,h,d,c,a)
    }
    block(0,20.56,-.3,w,5.1,.24,dark)
    for(const sign of [-1,1])block(sign*w/2,20.5,0,.17,5.2,.8,oak)
    for(let j=0;j<=6;j++){
      const y=18.19+j*.82
      block(0,y,0,w+.24,.13,.94,oak)
      block(0,y,.465,w+.24,.052,.04,edge)
      if(j===6)break
      for(let u=-w*.5+.12;u<w*.5-.34;){
        const size=.13+.17*random(),h=.43+random()*.24
        block(u+size/2,y+.07+h/2,.09,size,h,.55,pick(covers))
        const dx=u+size/2
        piece('title'+Math.floor(random()*12),x+dx*Math.cos(a)+.373*Math.sin(a),y+.07+h/2,z-dx*Math.sin(a)+.373*Math.cos(a),size*.78,h*.6,1,'#ffffff',a)
        for(const k of [.13,.87])block(u+size/2,y+.07+h*k,.375,size*.92,.017,.025,brass)
        u+=size+.022
      }
    }
    for(let i=0;i<19;i++){
      const dx=(random()-.5)*w
      piece('fruit',x+dx*Math.cos(a),23.28+random()*.18,z-dx*Math.sin(a),.31,.22,.29,pick(['#55752e','#7e8c3a','#405327']))
    }
  }
  shapes.fruit=shapes.orb
  for(const x of [-3.75,0,3.75])shelf(x,-12.36,0,3.45)
  for(const s of [-1,1])for(const z of [-10.17,-6.4])shelf(s*5.35,z,-s*pi/2,3.36)
  shapes.rug=shapes.pole
  materials.rug=new T.MeshStandardMaterial({map:surface('linen'),roughness:1})
  for(const [r,y,c] of [[3.12,18.025,'#752e21'],[2.92,18.05,brass],[2.81,18.079,'#873728']])
    piece('rug',0,y,-8.64,r,.045,r,c)
  for(let i=0;i<22;i++){
    const a=i*2*pi/22
    for(const s of [-1,1]){
      const b=a+.045*s
      piece('orb',2.21*Math.sin(b),18.104,-8.64+2.21*Math.cos(b),.072,.012,.218,'#e3a55c',b-s*.53)
    }
    box(2.55*Math.sin(a),18.11,-8.64+2.55*Math.cos(a),.26,.02,.26,brass,a+.78)
  }
  // Panelled walnut counter, raised mouldings and an inlaid tree of life.
  const walnut='#61301b',cherry='#a35629',gilt='#d29b48'
  box(0,18.79,-10.02,4.38,1.34,1.35,walnut)
  for(const [y,w,h,c] of [[18.22,4.63,.17,dark],[18.34,4.52,.07,edge],[19.34,4.6,.12,cherry],
    [19.43,4.74,.06,gilt],[19.54,4.91,.17,walnut],[19.65,4.82,.07,cherry]])
    box(0,y,-10.02,w,h,1.64,c)
  for(const x of [-1.44,0,1.44]){
    box(x,18.82,-9.32,1.26,.83,.09,cherry)
    box(x,18.82,-9.26,1.14,.73,.07,dark)
    box(x,18.82,-9.21,1.07,.66,.05,walnut)
    beam([x,18.54,-9.17],[x,19.07,-9.17],.021,gilt)
    for(const s of [-1,1])for(let j=0;j<3;j++){
      const y=18.62+j*.13
      beam([x,y,-9.17],[x+s*(.36-j*.08),y+.16,-9.17],.016,gilt)
      piece('orb',x+s*(.32-j*.08),y+.16,-9.16,.105,.039,.024,gilt,0,s*.56)
    }
  }
  for(const x of [-2.14,-.72,.72,2.14]){
    pole(x,18.85,-9.25,.077,.98,.077,cherry)
    for(const y of [18.46,19.24])pole(x,y,-9.25,.1,.049,.1,gilt)
  }
  // Leather writing mat and open ledger.
  box(0,19.7,-9.95,2.1,.035,1.18,'#244434')
  for(const s of [-1,1]){
    box(.355*s,19.8,-9.95,.72,.12,.94,'#f0cf91',0,s*.14)
    for(let i=0;i<8;i++)box(.355*s,19.865,-10.3+i*.096,.36+.2*random(),.007,.015,dark,0,s*.14)
  }
  // Blown glass jars with moss cushions and tiny points of light.
  shapes.jar=new T.LatheGeometry([[0,0],[.26,0],[.31,.06],[.32,.53],[.30,.62],[.22,.69],[.22,.8],[.25,.82],[.25,.86],[.21,.86]].map(p=>new T.Vector2(...p)),40)
  materials.jar=new T.MeshPhongMaterial({transparent:true,opacity:.24,depthWrite:false,shininess:80,specular:0xffffff,side:T.DoubleSide})
  const halo=document.createElement('canvas')
  halo.width=halo.height=64
  const brush=halo.getContext('2d'),gradient=brush.createRadialGradient(32,32,0,32,32,32)
  gradient.addColorStop(0,'#ffffcb');gradient.addColorStop(.18,'#ffde50b0');gradient.addColorStop(1,'#ff960000')
  brush.fillStyle=gradient;brush.fillRect(0,0,64,64)
  const gleam=new T.SpriteMaterial({map:new T.CanvasTexture(halo),transparent:true,blending:T.AdditiveBlending,depthWrite:false})
  function jar(x,y,z){
    piece('jar',x,y,z,1,1,1,'#b6e8c2')
    pole(x,y+.88,z,.218,.12,.218,oak)
    pole(x,y+.77,z,.235,.04,.235,gilt)
    for(let j=0;j<20;j++){
      const a=j*2.4,r=Math.sqrt(random())*.21
      piece('orb',x+r*Math.sin(a),y+.1+random()*.05,z+r*Math.cos(a),.106,.093,.105,pick(['#77833c','#405420','#596432']))
    }
    for(let j=0;j<7;j++){
      const u=x+random()*.34-.17,v=y+.23+random()*.41,w=z+.28*random()-.14
      piece('glow',u,v,w,.018,.018,.018,'#fffac2')
      const spark=new T.Sprite(gleam)
      spark.scale.setScalar(.235);spark.position.set(u,v,w);tree.add(spark)
    }
    light(x,y+.43,z,0xffce56,.82,1.86)
  }
  jar(-1.77,19.69,-9.86)
  for(const s of [-1,1]){
    const x=s*2.68,z=-7.28
    // Turned pedestal reading tables with flared branch feet.
    for(const [y,r,h,c] of [[18.17,.52,.12,dark],[18.3,.34,.19,cherry],[18.74,.16,.85,walnut],
      [18.94,.24,.09,gilt],[19.11,.38,.19,cherry],[19.24,1,.16,walnut],[19.34,1.02,.049,gilt],[19.4,1.04,.09,cherry]])
      pole(x,y,z,r,h,r,c)
    for(let j=0;j<5;j++){
      const a=j*2*pi/5
      for(const dy of [-1,1])beam([x,18.72,z],[x+.78*Math.sin(a),18.72+dy*.57,z+.78*Math.cos(a)],.083,oak)
    }
    jar(x+s*.35,19.45,z)
    for(let j=0;j<3;j++){
      const u=x-.36*s,v=19.52+j*.145
      box(u,v,z,.62,.14,.73,pick(covers))
      box(u,v,z+.36,.59,.134,.021,pick(covers))
      for(const k of [-1,1])box(u+k*.244,v,z+.376,.017,.124,.01,brass)
      piece('title'+(j+(s+1)*3),u,v,z+.378,.112,.38,1,'#ffffff',0,pi/2)
    }
  }
  // Quill and inkpot.
  pole(1.61,19.8,-10,.15,.22,.15,'#23191d')
  pole(1.61,19.94,-10,.105,.08,.105,gilt)
  piece('orb',1.81,20.36,-10,.105,.39,.044,'#d7853c',0,-.48)
  beam([1.61,19.9,-9.96],[1.99,20.71,-9.96],.014,'#f1d394')
  for(const [x,z] of [[-3.56,-10.9],[3.56,-10.9],[0,-8.57]]){
    pole(x,23.43,z,.042,1.8,.042,dark)
    piece('glow',x,22.41,z,.29,.48,.29,'#ffda75')
    for(const dy of [-.47,.47])pole(x,22.41+dy,z,.38,.12,.38,brass)
    light(x,22.15,z,0xffb653,21,8)
  }
  // A rolling ladder against the rear stacks.
  for(const x of [-3.22,-2.28])beam([x,18,-10.58],[x,23.28,-11.88],.072,edge)
  for(let i=0;i<10;i++)box(-2.75,18.32+i*.49,-10.66-i*.12,1,.095,.15,edge)
  for(const [kind,parts] of Object.entries(batches)){
    const lit=kind==='glow'||kind==='pane'
    const mesh=new T.InstancedMesh(shapes[kind],materials[kind]??(lit?new T.MeshBasicMaterial():new T.MeshStandardMaterial({
      map:surface(kind==='trunk'?'bark':kind==='crown'||kind==='fruit'?'needles':'wood'),roughness:.63})),parts.length)
    parts.forEach(([m,c],i)=>{mesh.setMatrixAt(i,m);mesh.setColorAt(i,c)})
    mesh.castShadow=!lit&&!materials[kind]?.transparent;mesh.receiveShadow=!lit;tree.add(mesh)
  }
  // Only animate the projected sparks. The static woodland needn't redraw every frame.
  const layer=document.createElement('canvas'),ctx=layer.getContext('2d')
  layer.style.pointerEvents='none'
  document.getElementById('scene').after(layer)
  const flies=Array.from({length:96},(_,i)=>{
    const a=pi/2+i*turn
    return {p:new V(...polar(a,1.03+i*18/steps+random()*.72,4.75+random()*1.13)).add(tree.position),phase:random()*2*pi}
  })
  let frame=0,previous=0
  function sparkle(ms){
    frame=requestAnimationFrame(sparkle)
    if(ms-previous<35)return
    previous=ms
    const w=layer.width,h=layer.height,t=ms*.001
    ctx.clearRect(0,0,w,h)
    for(const {p,phase} of flies){
      if((p.x-913)*(camera.position.x-913)+(p.z-128)*(camera.position.z-128)<-25)continue
      const pos=p.clone()
      pos.x+=.24*Math.sin(t+phase);pos.y+=.21*Math.sin(1.8*t+phase)
      pos.project(camera)
      if(Math.abs(pos.z)>1)continue
      const u=w*(1+pos.x)/2,v=h*(1-pos.y)/2
      const power=.16+.84*Math.pow(.5+.5*Math.sin(t*(2+phase*.31)+phase),2)
      const r=Math.max(5,Math.min(25,h*1.62/camera.position.distanceTo(p)))
      const g=ctx.createRadialGradient(u,v,0,u,v,r)
      g.addColorStop(0,'#ffffbd');g.addColorStop(.1,'#fff998');g.addColorStop(.28,'#ffe54177');g.addColorStop(1,'#ffd53000')
      ctx.globalAlpha=power;ctx.fillStyle=g;ctx.fillRect(u-r,v-r,r*2,r*2)
    }
  }
  return function show(outside,inside,w,h){
    for(const l of lights)l.visible=inside?l.position.y>19&&l.position.z<-4:outside&&l.position.z>=-4
    layer.hidden=!outside
    if(outside){
      if(layer.width!==w||layer.height!==h){layer.width=w;layer.height=h}
      if(!frame)frame=requestAnimationFrame(sparkle)
    }else{cancelAnimationFrame(frame);frame=0}
  }
}
