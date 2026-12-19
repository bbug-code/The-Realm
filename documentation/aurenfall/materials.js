// Offline surface library. Grain, wear and relief share the same coordinates.
const surfaceMaps=new Map()
function detailRandom(seed){
  return ()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
}
function surface(type){
  if(surfaceMaps.has(type))return surfaceMaps.get(type)
  const rand=detailRandom(532),n=['wood','bark','linen','wool','slate','plaster','stone','masonry','needles'].includes(type)?1024:512
  const canvas=document.createElement('canvas')
  canvas.width=canvas.height=n
  const c=canvas.getContext('2d'),pixels=c.createImageData(n,n)
  const layer=new Float32Array(n*n)
  function noise(nx,ny,strength){
    const field=Float32Array.from({length:nx*ny},()=>rand()-.5)
    for(let y=0;y<n;y++){
      const v=y*ny/n,j=Math.floor(v),b=v-j,p=j*nx,q=(j+1)%ny*nx
      for(let x=0;x<n;x++){
        const u=x*nx/n,i=Math.floor(u),a=u-i,k=(i+1)%nx
        layer[y*n+x]+=strength*((field[p+i]*(1-a)+field[p+k]*a)*(1-b)+(field[q+i]*(1-a)+field[q+k]*a)*b)
      }
    }
  }
  const timber=['wood','bark','boards','shingle'].includes(type)
  if(timber){
    noise(3,38,88);noise(13,180,82);noise(49,370,57);noise(95,490,35)
  }else{
    noise(6,6,48);noise(25,25,57);noise(92,92,68);noise(225,225,55)
  }
  const tau=2*Math.PI
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
    const a=tau*x/n,b=tau*y/n
    let v=222+layer[y*n+x]+(rand()-.5)*49
    if(timber){
      const vertical=type==='bark'||type==='boards',u=vertical?b:a,t=vertical?a:b
      const knot=Math.exp(-4*(1-Math.cos(u-2))-17*(1-Math.cos(t-3)))
      const grain=t+.034*Math.sin(2*u+3*t)+.014*Math.sin(4*u+9*t)+.22*knot*Math.sin(12*(t-3))
      const row=(Math.floor(grain*n/tau)+n)%n
      v=220+layer[row*n+(vertical?y:x)]+(rand()-.5)*49-88*knot
      v-=Math.pow(.5+.5*Math.cos(26*grain+1.7*Math.sin(5*grain)),9)*(type==='bark'?132:82)
    }
    if(type==='rings'){
      const r=Math.hypot(x-260,y-246)
      v-=Math.pow(.5+.5*Math.cos(.42*r+.52*Math.sin(4*Math.atan2(y-246,x-260))+.009*layer[y*n+x]),5)*81
    }
    if(type==='water')v+=29*Math.sin(31*b+2*Math.sin(3*a+2*b)+Math.sin(6*a))+16*Math.cos(51*b+Math.cos(8*a+2*b))
    if(type==='linen'){
      const warp=128*a+.55*Math.sin(4*b),weft=128*b+.42*Math.cos(3*a)
      v+=34*Math.cos(warp)+34*Math.cos(weft)+42*Math.sin(warp*.5)*Math.cos(weft*.5)
    }
    if(type==='masonry'||type==='shingle'||type==='boards'){
      const stone=type==='masonry',board=type==='boards'
      const dy=board?n:stone?n/8:n/4,dx=board?n/8:stone?n/4:n/8
      const row=Math.floor(y/dy)
      const u=(x+(row%2)*dx/2+(stone?layer[y*n+x]*.036:0)+n)%n
      const col=Math.floor(u/dx),f=u%dx,g=(y+(stone?layer[y*n+x]*.038:0)+dy)%dy
      const edge=Math.min(f,dx-f,g,dy-g)
      v+=21*Math.sin(83*row+47*col)
      if(edge<1.6*n/512)v*=stone?.49:.29
      else if(edge<4*n/512)v*=g<4||f<4?1.14:.77
      if(!stone&&!board)v*=.57+.46*Math.min(1,g/40)
    }
    pixels.data.set([v,v,v,255],4*(y*n+x))
  }
  c.putImageData(pixels,0,0)
  const count=type==='wool'?78000:timber||['linen','needles'].includes(type)?42000:0
  for(let i=0;i<count;i++){
    const x=n*rand(),y=n*rand(),d=type==='wool'?rand()*26-13:type==='needles'?18*Math.sin(x*.12):2
    c.strokeStyle=rand()<.5?'#2817077d':'#fff1d3aa'
    c.lineWidth=.54+rand()*1.18
    c.beginPath();c.moveTo(x,y)
    if(timber&&type!=='bark'&&type!=='boards')c.quadraticCurveTo(x+9,y+1,x+12+rand()*47,y+rand()*2)
    else c.quadraticCurveTo(x+d,y+5,x+d*.6,y+8+rand()*15)
    c.stroke()
  }
  // Fine splits follow the direction of the stock, with a worn, raised lip.
  if(timber||type==='plaster'){
    c.save()
    if(type==='bark'||type==='boards'){c.translate(n,0);c.rotate(Math.PI/2)}
    const plaster=type==='plaster',bark=type==='bark'
    for(let i=0;i<(plaster?5200:bark?1950:860);i++){
      const x=n*rand(),y=n*rand(),length=plaster?4+rand()*31:13+rand()*114
      const w=.45+rand()*(bark?6:plaster?2:1.7)
      const slope=(rand()-.5)*(plaster?18:bark?11:3)
      c.beginPath();c.moveTo(x,y)
      for(let j=1;j<=7;j++)c.lineTo(x+length*j/7,y+slope*j/7+(rand()-.5)*w*1.5)
      c.lineWidth=w;c.strokeStyle=plaster?'#66452644':'#351a108a';c.stroke()
      c.save();c.translate(0,w*.86);c.lineWidth=w*.52;c.strokeStyle='#fff1c995';c.stroke();c.restore()
    }
    c.restore()
  }
  if(type==='leaf'){
    for(const side of [-1,1])for(let j=0;j<12;j++){
      const y=490-j*39
      c.beginPath();c.moveTo(256,y);c.quadraticCurveTo(256+side*106,y-31,256+side*252,y-140)
      c.strokeStyle='#644e2b80';c.lineWidth=5;c.stroke()
      c.strokeStyle='#fffbd4';c.lineWidth=2.4;c.stroke()
    }
    c.fillStyle='#fffbd3';c.fillRect(252,0,8,512)
  }
  if(type==='glass'){
    const glow=c.createRadialGradient(250,224,20,252,242,330)
    glow.addColorStop(0,'#fffbd2');glow.addColorStop(.49,'#ffbd51');glow.addColorStop(1,'#693019')
    c.fillStyle=glow;c.fillRect(0,0,n,n)
    c.strokeStyle='#1b100d';c.lineWidth=10
    for(let i=-12;i<=12;i++)for(const sign of [-1,1]){
      c.beginPath();c.moveTo(i*128,0);c.lineTo(i*128+sign*512,512);c.stroke()
    }
  }
  if(type==='slate'){
    for(let j=0;j<12;j++){
      const x=j*n/12,w=n/12
      c.fillStyle='rgba(18,21,15,'+(.02+rand()*.28)+')'
      c.fillRect(x,0,w,n)
      c.fillStyle='#141b16';c.fillRect(x,0,4.1,n)
      c.fillStyle='#f8e9bd85';c.fillRect(x+4,0,2,n)
    }
    const edge=c.createLinearGradient(0,0,0,n)
    edge.addColorStop(0,'#171b18b0');edge.addColorStop(.32,'#13160f00');edge.addColorStop(.94,'#ffeab627');edge.addColorStop(1,'#13160fca')
    c.fillStyle=edge;c.fillRect(0,0,n,n)
  }
  const map=new THREE.CanvasTexture(canvas)
  map.wrapS=map.wrapT=THREE.RepeatWrapping;map.anisotropy=4
  surfaceMaps.set(type,map)
  return map
}

// Shared high-detail meshes are selected by camera distance per local batch.
const detailMeshes=[]
function fineMesh(mesh,geometry,range){
  if(!geometry)return
  mesh.computeBoundingSphere()
  detailMeshes.push({mesh,base:mesh.geometry,fine:geometry,range})
}
function setMeshDetail(camera,inside,compact){
  for(const {mesh,base,fine,range} of detailMeshes){
    const near=!inside&&mesh.boundingSphere.distanceToPoint(camera.position)<range*(compact?.72:1)
    mesh.geometry=near?fine:base
  }
}

// Increase the radius in small steps so highlights travel around the bevel.
function easedBox(radius=.035,steps=1){
  const count=steps*2+1
  const g=new THREE.BoxGeometry(1,1,1,count,count,count),p=g.attributes.position,uv=g.attributes.uv
  const inner=.5-radius,v=new THREE.Vector3(),core=v.clone()
  const point=t=>Math.sign(t)*(inner+radius*Math.max(0,(Math.abs(t)*count-.5)/steps))
  const edge=t=>.5+point(t-.5)
  for(let i=0;i<p.count;i++){
    v.set(point(p.getX(i)),point(p.getY(i)),point(p.getZ(i)))
    core.copy(v).clampScalar(-inner,inner)
    v.sub(core).normalize()
    g.attributes.normal.setXYZ(i,v.x,v.y,v.z)
    v.multiplyScalar(radius).add(core)
    p.setXYZ(i,v.x,v.y,v.z)
    uv.setXY(i,edge(uv.getX(i)),edge(uv.getY(i)))
  }
  return g
}

// Actual bark ridges and knots along the trunk, shared across nearby trees.
function ridgedTimber(top){
  const g=new THREE.CylinderGeometry(top,1,1,96,24),p=g.attributes.position
  for(let i=0;i<p.count;i++){
    const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(z,x)
    const phase=18*a+.8*Math.sin(7*y+3*a)+.42*Math.cos(17*y+5*a)
    const r=1+.046*Math.sin(phase)+.024*Math.cos(31*a-4*y)+.013*Math.sin(45*a+17*y)
    p.setXYZ(i,x*r,y,z*r)
  }
  g.computeVertexNormals()
  return g
}
function finish(type,round=false){
  const T=THREE,map=surface(type)
  const metal=type==='metal'
  const mat=new T.MeshStandardMaterial({map,bumpMap:map,
    bumpScale:type==='masonry'?.18:type==='linen'?.081:metal?.022:.118,
    roughness:metal?.34:type==='wood'?.62:.89,metalness:metal?.49:0})
  if(type==='linen'){map.repeat.set(4,4)}
  if(type==='slate'||type==='glass'){
    mat.onBeforeCompile=shader=>{
      shader.vertexShader=shader.vertexShader.replace('#include <uv_vertex>',type==='glass'?
        '#include <uv_vertex>\nvMapUv.x+=.5;vEmissiveMapUv.x+=.5;':
        '#include <uv_vertex>\nvMapUv=vec2(uv.y+fract(instanceMatrix[3].y*.713),uv.x);vBumpMapUv=vMapUv;')
    }
    mat.customProgramCacheKey=()=>type
  }
  // Instance dimensions set course spacing. Offset the grain per board.
  if(['wood','bark','masonry','shingle','boards','plaster'].includes(type)){
    mat.customProgramCacheKey=()=>type+round
    mat.onBeforeCompile=shader=>{
      shader.vertexShader=shader.vertexShader.replace('#include <uv_vertex>',`
        #include <uv_vertex>
        vec3 size=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
        vec2 span=abs(normal.x)>.7?size.zy:abs(normal.y)>.7?size.xz:size.xy;
        vec2 grainUv=uv;
        ${round?'span=vec2(6.283185*size.x,size.y);':''}
        ${type==='masonry'?'grainUv*=max(vec2(1.),floor(span/5.6+.5));':
          type==='boards'?'grainUv=uv+vec2(.5,0.);':
          type==='shingle'?'grainUv*=max(vec2(1.),floor(span/5.+.5));':
          (type==='wood'?'if(span.y>span.x){grainUv=uv.yx;span=span.yx;}':'')+
          'grainUv*=max(vec2(.39),span/vec2(4.,3.));grainUv+=fract(instanceMatrix[3].xz*vec2(.371,.739));'}
        vMapUv=grainUv;
        vBumpMapUv=grainUv;
      `)
    }
  }
  return mat
}

// Branch sprays and meadow blades use cutout silhouettes even in close views.
function foliageMap(kind){
  const canvas=document.createElement('canvas'),c=canvas.getContext('2d')
  canvas.width=canvas.height=512
  const rand=detailRandom(8291)
  const tint=v=>'rgb('+v+','+v+','+v+')'
  function line(x,y,u,v,w,t){
    c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.lineWidth=w;c.strokeStyle=tint(t);c.stroke()
  }
  if(kind==='grass'){
    for(let i=0;i<135;i++){
      const x=80+rand()*352,r=rand()*2-1,h=(.33+rand()*.65)*(1-Math.abs(r)*.46)*508
      const g=c.createLinearGradient(x,512,x,512-h)
      g.addColorStop(0,'#393329');g.addColorStop(.72,tint(128+rand()*94));g.addColorStop(1,'#fffbd5')
      c.fillStyle=g;c.beginPath();c.moveTo(x,512)
      c.quadraticCurveTo(x+12,512-h*.73,x+r*96,512-h)
      c.quadraticCurveTo(x+4,512-h*.73,x-6,512);c.fill()
    }
  }else if(kind==='pine'){
    for(let s=0;s<3;s++){
      const base=250+(s-1)*130,top=110*Math.abs(s-1)+18
      line(254,512,base,top,6,110)
      for(let i=1;i<30;i++){
        const t=i/30,x=254+(base-254)*t,y=512+(top-512)*t,side=i%2?1:-1
        const dx=side*(.9+rand()*.5)*(1-t*.67)*113,dy=-35-rand()*47
        const light=126+rand()*90
        line(x,y,x+dx,y+dy,4,light)
        for(let j=0;j<32;j++){
          const f=j/32,u=x+f*dx,v=y+f*dy
          line(u,v,u+side*(10+rand()*18),v+(j%2?-1:1)*rand()*28-13,2+rand()*2,light+rand()*48)
        }
      }
    }
  }else{
    for(let k=0;k<14;k++){
      const x=76+rand()*360,y=59+rand()*309
      line(255,512,x,y,3,92)
      for(let j=0;j<17;j++){
        const t=j/17,u=255+(x-255)*t,v=512+(y-512)*t
        c.save();c.translate(u,v);c.rotate((j%2?1:-1)*(.35+rand()*1.1))
        const len=27+rand()*42
        c.beginPath();c.moveTo(0,0)
        for(const sign of [-1,1]){
          const ys=sign===1?[.35,.25,.59,.48,.81,.7,1]:[.7,.81,.48,.59,.25,.35,0]
          ys.forEach((f,i)=>c.lineTo(sign*len*[.11,.31,.19,.39,.13,.21,0][i],-f*len))
        }
        c.fillStyle=tint(96+84*t+rand()*86);c.fill()
        line(0,0,0,-len*.94,1.35,237)
        for(const side of [-1,1])for(let k=1;k<5;k++){
          const y=-len*k*.15
          line(0,y,len*side*.18,y-len*.17,.8,218)
        }
        c.restore()
      }
    }
  }
  // Keep the transparent borders white under filtering, so distant leaves
  // do not acquire black outlines as their alpha mipmaps shrink.
  const pixels=c.getImageData(0,0,512,512)
  for(let i=0;i<pixels.data.length;i+=4){
    if(!pixels.data[i+3])pixels.data.fill(231,i,i+3)
  }
  c.putImageData(pixels,0,0)
  const map=new THREE.CanvasTexture(canvas)
  map.anisotropy=2
  return map
}

// Place articulated foliage around an opaque inner crown. Entire patches
// drop out at a distance, leaving the base meshes for the territory view.
function addFoliage(scene,batches,terrainSamples){
  const T=THREE,random=detailRandom(411),q=new T.Quaternion(),pos=new T.Vector3(),size=new T.Vector3()
  const dummy=new T.Object3D(),patches=new Map()
  function card(x,y,z,w,h,yaw,pitch,roll,color){
    const key=Math.floor(x/44)*100+Math.floor(z/44)
    if(!patches.has(key))patches.set(key,[])
    dummy.position.set(x,y,z);dummy.rotation.set(pitch,yaw,roll,'YXZ')
    dummy.scale.set(w,h,1);dummy.updateMatrix()
    patches.get(key).push([dummy.matrix.clone(),color])
  }
  for(const kind of ['pine','leaves','grass']){
    const g=new T.PlaneGeometry(1,1,2,2)
    const vertices=g.attributes.position
    for(let j=0;j<vertices.count;j++){
      const x=vertices.getX(j),y=vertices.getY(j)
      vertices.setZ(j,.085-.44*x*x-.16*y*y)
    }
    g.computeVertexNormals()
    const mat=new T.MeshLambertMaterial({map:foliageMap(kind),alphaTest:.43,alphaToCoverage:true,side:T.DoubleSide})
    if(kind==='grass'){
      for(const [x,y,z,w,h,c] of terrainSamples){
        const a=random()*Math.PI
        for(let i=0;i<2;i++)card(x,y+h*.4,z,w,h,a+i*1.57,.1,0,c)
      }
    }else for(const [m,c] of batches[kind]){
      m.decompose(pos,q,size)
      const {x,y,z}=pos,a=random()*6.28
      if(kind==='pine'){
        for(let j=0;j<27;j++){
          const u=j*2.4+a,t=j/27,r=size.x*(.93-.79*t)
          card(x+r*Math.sin(u),y+size.y*(t*.85-.39),z+r*Math.cos(u),
            size.x*(1.24-.68*t),size.y*(.39-.13*t),u,-.73,(random()-.5)*.55,c)
        }
      }else{
        for(let j=0;j<13;j++){
          const u=j*2.4+a,t=(j+.5)/13*1.85-.85,r=Math.sqrt(1-t*t)
          card(x+size.x*r*Math.sin(u),y+size.y*t,z+size.z*r*Math.cos(u),
            size.x*1.26,size.y*1.17,u,-Math.asin(t),random()-.5,c)
        }
      }
    }
    for(const tile of patches.values()){
      const mesh=new T.InstancedMesh(g,mat,tile.length)
      tile.forEach(([m,c],i)=>{mesh.setMatrixAt(i,m);mesh.setColorAt(i,c)})
      mesh.computeBoundingSphere()
      mesh.userData.detailRange=kind==='grass'?56:132
      mesh.receiveShadow=true;scene.add(mesh)
    }
    patches.clear()
  }
}

// Bake local occlusion into ground vertices. The directional shadow is separate.
function groundShade(world){
  const ground=world.getObjectByName('Aurenfall ground')
  const {position,color}=ground.geometry.attributes
  const shade=new Float32Array(position.count)
  const p=new THREE.Vector3(),s=new THREE.Vector3(),q=new THREE.Quaternion(),m=new THREE.Matrix4()
  const columns=ground.userData.columns
  function contact(x,z,rx,rz,power){
    for(let j=Math.max(0,Math.floor(z-rz));j<=Math.min(630,z+rz);j++){
      for(let i=Math.max(540,Math.floor(x-rx));i<=Math.min(1258,x+rx);i++){
        const k=j*columns+i-540,r=((i-x)/rx)**2+((j-z)/rz)**2
        if(r<1)shade[k]=Math.max(shade[k],power*(1-r)**2)
      }
    }
  }
  world.traverse(o=>{
    if(!o.isInstancedMesh)return
    const building=o.parent.name==='Aurenfall settlements'
    if(!building&&!['trunk','log','stone','moss','pine','leaves'].includes(o.name))return
    for(let i=0;i<o.count;i++){
      o.getMatrixAt(i,m);m.decompose(p,q,s)
      const x=p.x,z=p.z
      if(building){
        const k=Math.round(z)*columns+Math.round(x)-540
        if(p.y-s.y*.5>position.getY(k)+.72||Math.max(s.x,s.z)<.35)continue
        const e=m.elements,rx=Math.abs(e[0])+Math.abs(e[8]),rz=Math.abs(e[2])+Math.abs(e[10])
        contact(x,z,rx*.79+1.25,rz*.79+1.25,.69)
      }else if(o.name==='leaves'||o.name==='pine'){
        contact(x,z,s.x*1.75,s.z*1.75,.3)
      }else if(o.name==='trunk'){
        contact(x,z,s.x*3.5,s.z*3.5,.73)
      }else if(o.name==='log'){
        for(let j=-5;j<=5;j++)contact(x+j*m.elements[4]/10,z+j*m.elements[6]/10,1.8,1.8,.76)
      }else contact(x,z,s.x*1.45+.6,s.z*1.45+.6,.57)
    }
  })
  for(let i=0;i<shade.length;i++){
    const f=1-shade[i]
    color.setXYZ(i,color.getX(i)*f,color.getY(i)*f,color.getZ(i)*f)
  }
  color.needsUpdate=true
}

// Staggered fired-clay courses stay aligned with the fine brick meshes.
function paveVillages(material,geometry,weights){
  const T=THREE,canvas=document.createElement('canvas'),random=detailRandom(2851)
  canvas.width=canvas.height=1024
  const c=canvas.getContext('2d')
  c.fillStyle='#684638';c.fillRect(0,0,1024,1024)
  for(let row=0;row<16;row++){
    for(let i=0;i<8;i++){
      const left=i*128+(row%2)*64,y=row*64+2,l=164+random()*72
      const green=.39+.22*random()
      for(const x of [left,left-1024]){
        const g=c.createLinearGradient(x,y,x+4,y+61)
        for(const [stop,f] of [[0,.54],[.1,1.12],[.38,1],[.89,.93],[1,.47]]){
          g.addColorStop(stop,'rgb('+l*f+','+l*green*f+','+l*.27*f+')')
        }
        c.fillStyle=g;c.beginPath()
        c.roundRect(x+2,y,124,60,[5,7,5,6]);c.fill()
      }
    }
  }
  const texels=c.getImageData(0,0,1024,1024)
  for(let i=0;i<texels.data.length;i+=4){
    const grain=(random()-.5)*59
    for(let k=0;k<3;k++)texels.data[i+k]+=grain
  }
  c.putImageData(texels,0,0)
  const stones=new T.CanvasTexture(canvas)
  stones.wrapS=stones.wrapT=T.RepeatWrapping;stones.anisotropy=6
  geometry.setAttribute('cobbles',new T.Float32BufferAttribute(weights,1))
  material.onBeforeCompile=shader=>{
    shader.uniforms.cobbleMap={value:stones}
    shader.vertexShader='attribute float cobbles; varying float paving;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n paving=cobbles;')
    shader.fragmentShader='uniform sampler2D cobbleMap; varying float paving;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
      #include <map_fragment>
      vec3 cobble=texture2D(cobbleMap,vMapUv*5.5).rgb;
      diffuseColor.rgb=mix(diffuseColor.rgb,cobble*cobble*diffuseColor.rgb*1.18,paving);
    `)
  }
}

// Cupped petals in three offset rings around a raised seed head.
function gardenBloom(){
  const pos=[],uv=[],index=[]
  for(let ring=0;ring<3;ring++){
    const count=15-ring*4
    for(let j=0;j<count;j++){
      const a=j*2*Math.PI/count+ring*1.7
      for(let i=0;i<=5;i++)for(let k=-1;k<=1;k++){
        const t=i/5,r=.06+t*(.94-ring*.23),w=k*(.027+.18*Math.sin(t*2.83))
        const y=.03+ring*.19+t*(.78+ring*.14)-t*t*.78+.09*k*k
        const p=pos.length/3
        pos.push(Math.cos(a)*r-Math.sin(a)*w,y,Math.sin(a)*r+Math.cos(a)*w)
        uv.push(.5+k*.5,t)
        if(i&&k>-1)index.push(p-4,p-3,p,p-4,p,p-1)
      }
    }
  }
  const g=new THREE.BufferGeometry()
  g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3))
  g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2))
  g.setIndex(index);g.computeVertexNormals()
  return g
}
