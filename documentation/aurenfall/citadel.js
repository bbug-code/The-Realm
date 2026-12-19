// Exterior study. Locations share the parchment coordinate system with landscape.js.
function buildCitadel(scene,ground){
  const T=THREE,V=T.Vector3,pi=Math.PI,tau=2*pi
  const group=new T.Group()
  group.name='Aurenfall settlements'
  scene.add(group)
  let seed=296
  const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
  const pick=list=>list[Math.floor(rand()*list.length)]
  const wood='#653d25',oak='#99572e',stone='#cba470',trim='#f2ce91',base='#93704d',
    copper='#bd592b',gold='#ffb628',iron='#40322a',glass='#392521',cream='#ffe1a3'
  const shapes={
    box:new T.BoxGeometry(),round:new T.CylinderGeometry(1,1,1,96),
    rod:new T.CylinderGeometry(1,1,1,16),ball:new T.IcosahedronGeometry(1,2),
    fruit:new T.IcosahedronGeometry(1,1),roof:new T.ConeGeometry(1,1,4,1,false,pi/4),
    dome:new T.SphereGeometry(1,160,80,0,tau,0,pi/2)
  }
  shapes.linen=new T.BoxGeometry(1,1,1,112,1,96)
  // Slight canvas sag between the awning rails.
  const cloth=shapes.linen.attributes.position
  for(let i=0;i<cloth.count;i++){
    const x=cloth.getX(i),z=cloth.getZ(i)
    const slack=(1-4*x*x)*(.54+.11*Math.cos(z*11+2*x))
    const ripple=.067*Math.sin(z*49+2*x)+.032*Math.cos(97*z-7*x)
    cloth.setY(i,cloth.getY(i)-slack+ripple)
  }
  shapes.linen.computeVertexNormals()
  shapes.fringe=shapes.box
  shapes.wall=shapes.box
  shapes.drum=shapes.round
  shapes.joinery=easedBox()
  shapes.tile=easedBox(.015)
  shapes.shingle=shapes.box
  shapes.plaster=shapes.box
  shapes.fitting=easedBox()

  shapes.wool=new T.SphereGeometry(1,112,80)
  const fleece=shapes.wool.attributes.position
  for(let i=0;i<fleece.count;i++){
    const x=fleece.getX(i),y=fleece.getY(i),z=fleece.getZ(i)
    const r=1+.052*Math.sin(28*x+9*z)*Math.cos(23*y-14*z)
    fleece.setXYZ(i,x*r,y*r,z*r)
  }
  shapes.wool.computeVertexNormals()
  function silhouette(name,points){
    const s=new T.Shape(points.map(([x,y])=>new T.Vector2(x,y)))
    const g=new T.ExtrudeGeometry(s,{depth:1,bevelEnabled:false,curveSegments:32})
    shapes[name]=g.translate(0,0,-.5)
  }
  const arch=[[-.5,0],[.5,0]]
  for(let i=0;i<=16;i++)arch.push([Math.cos(i*pi/16)*.5,.68+.32*Math.sin(i*pi/16)])
  silhouette('arch',arch)
  const sweep=[]
  for(let i=-10;i<=10;i++){
    const u=Math.abs(i)/10
    sweep.push([i/20,1-1.45*u+.45*u*u])
  }
  silhouette('swept',sweep)
  shapes.hip=new T.CylinderGeometry(.269,.7071,1,4,1,false,pi/4)
  shapes.slateCourse=easedBox(.023)
  shapes.leaded=shapes.arch
  shapes.bay=new T.CylinderGeometry(1,.92,1,12)
  shapes.witchRoof=new T.LatheGeometry([[0,0],[1,0],[.84,.069],[.61,.24],[.35,.5],[.14,.79],[0,1]].map(p=>new T.Vector2(...p)),96)
  shapes.door=shapes.arch
  shapes.blossom=gardenBloom()
  shapes.ivy=new T.PlaneGeometry(2,2,6,12)
  const blade=shapes.ivy.attributes.position
  for(let i=0;i<blade.count;i++){
    const u=blade.getX(i),v=blade.getY(i),t=(v+1)/2
    const width=Math.pow(Math.sin(Math.PI*t),.76)*(1.15-.46*t+.13*Math.cos(t*19))
    blade.setXYZ(i,u*width,v,-.48*Math.abs(u)*width+.56*v*v)
  }
  shapes.ivy.computeVertexNormals()
  shapes.window=shapes.arch
  shapes.lamp=shapes.box
  silhouette('flag',[[0,0],[.45,.07],[1,-.04],[.71,-.47],[1,-1],[.45,-.9],[0,-1]])
  silhouette('maple',[[0,-.6],[-.04,-.25],[-.36,-.32],[-.29,-.2],[-.58,.07],[-.43,.09],[-.49,.31],[-.18,.14],[-.22,.47],[-.1,.4],[0,.68],[.1,.4],[.22,.47],[.18,.14],[.49,.31],[.43,.09],[.58,.07],[.29,-.2],[.36,-.32],[.04,-.25]])
  silhouette('gable',[[-.5,0],[.5,0],[0,1]])
  const batches={}
  // Orient each complete building, including its trim, before batching.
  let frame=null
  function building(x,z,angle,draw,originX=x,originZ=z){
    frame=new T.Matrix4().makeTranslation(x,0,z)
      .multiply(new T.Matrix4().makeRotationY(angle))
      .multiply(new T.Matrix4().makeTranslation(-originX,0,-originZ))
    draw()
    frame=null
  }
  function part(kind,x,y,z,w,h,d,color,angle=0,tilt=0,roll=0){
    if(kind==='box'&&color==='#ffd162')kind='lamp'
    if(kind==='arch'&&['#ffbb45','#ffbd59',glass].includes(color))kind='window'
    if(kind==='box'){
      if([stone,base,'#958370'].includes(color)&&Math.max(w,h,d)>1.8)kind='wall'
      else if([cream,'#e6bf82','#f4dfb4'].includes(color)&&h>3)kind='plaster'
      else if([gold,iron].includes(color))kind='fitting'
      else if(w>3&&d>3&&h<.65&&Math.abs(roll)>.25)kind='shingle'
      else if(Math.max(w,h,d)>1)kind='joinery'
    }
    if(kind==='round'&&color===stone&&h>2)kind='drum'
    if(kind==='arch'&&(color===oak||color==='#80451f'||color==='#843527'))kind='door'
    const q=angle instanceof T.Quaternion?angle:new T.Quaternion().setFromEuler(new T.Euler(tilt,angle,roll,'YXZ'))
    const matrix=new T.Matrix4().compose(new V(x,y,z),q,new V(w,h,d))
    if(frame)matrix.premultiply(frame)
    ;(batches[kind]??=[]).push([matrix,new T.Color(color)])
  }
  const box=(...args)=>part('box',...args), round=(...args)=>part('round',...args)
  function beam(a,b,r,color){
    const p=new V(...a),end=new V(...b),dir=end.clone().sub(p),mid=p.lerp(end,.5)
    part('rod',mid.x,mid.y,mid.z,r,dir.length(),r,color,new T.Quaternion().setFromUnitVectors(new V(0,1,0),dir.normalize()))
  }
  function pennant(x,y,z,s){
    beam([x,y-.3,z],[x,y+3.7*s,z],.085*s,iron)
    part('ball',x,y+3.8*s,z,.2*s,.3*s,.2*s,gold)
    part('flag',x,y+3.48*s,z,3.35*s,1.47*s,.08,gold,.18)
    part('maple',x+.82*s,y+2.8*s,z-.23*s,.82*s,.82*s,.05,copper,.18)
  }
  function tower(x,z,y,r,h,domed){
    const top=y+h
    round(x,y+h/2-.4,z,r,h+.8,r,stone)
    for(const [v,w,d,c] of [[.3,1.08,1.2,base],[1.1,1.06,.32,trim],[h*.52,1.02,.23,base],[h-1.5,1.05,.34,base],[h-.97,1.09,.75,trim],[h-.38,1.12,.35,base]]){
      round(x,y+v,z,r*w,d,r*w,c)
    }
    const count=Math.ceil(r*3.6)
    for(let i=0;i<count;i++){
      const a=tau*i/count,dx=Math.sin(a),dz=Math.cos(a)
      box(x+dx*r,top-1.58,z+dz*r,.43,.93,.53,trim,a)
      if(i%2===0){
        for(const level of (h>17?[.31,.72]:[.57])){
          const v=y+level*h
          part('arch',x+dx*r,v,z+dz*r,.87,2.16,.21,base,a)
          part('leaded',x+dx*(r+.09),v+.08,z+dz*(r+.09),.5,1.8,.15,glass,a)
          box(x+dx*r,v,z+dz*r,.98,.16,.46,trim,a)
        }
      }
      if(!domed)box(x+dx*r,top+.44,z+dz*r,.86,1.21,.83,stone,a)
    }
    if(!domed)return
    if(h===13.6){
      // Dark, flared corner spires frame the copper cupolas of the main keep.
      for(let j=0;j<4;j++){
        const size=r*(1.25-j*.163)
        part('witchRoof',x,top+j*.94,z,size,9.2-j*.94,size,'#4d5851')
      }
      round(x,top+9.35,z,.23,.65,.23,gold)
      pennant(x,top+9.46,z,.79)
      return
    }
    const rise=r*1.14
    part('dome',x,top,z,r*1.1,rise,r*1.1,copper)
    round(x,top,z,r*1.14,.36,r*1.14,wood)
    for(let i=0;i<12;i++){
      const a=i*tau/12
      const point=t=>[x+Math.sin(a)*Math.cos(t)*r*1.1,top+rise*Math.sin(t),z+Math.cos(a)*Math.cos(t)*r*1.1]
      for(let j=0;j<6;j++)beam(point(j*pi/12),point((j+1)*pi/12),.072,'#e5934b')
    }
    round(x,top+rise,z,.38,.65,.38,gold)
    pennant(x,top+rise,z,r/4)
  }
  const Y=81.46
  // The central drum rises above two tiers of smaller domes and a crenellated gate.
  // Castle gate looks west across the common, with the cliff at its back.
  building(1199,355,pi/2,()=>{
    box(1149,Y-.75,370,43,1.65,30,base)
    box(1149,Y+6,372,30,12,19,stone)
    box(1149,Y+12,372,31,.55,20,trim)
    tower(1149,373,Y,5.8,28,true)
    // Gabled galleries below the keep, with autumn standards on the parapet.
    part('gable',1149,Y+12.25,365.2,9.2,5.7,5.8,trim)
    part('arch',1149,Y+12.62,362.24,1.54,3.4,.22,glass)
    box(1149,Y+14,362.08,.14,2.8,.16,gold)
    for(const side of [-1,1]){
      box(1149+side*2.5,Y+14.98,365.2,7.99,.57,6.85,copper,0,0,-side*.89)
      const bx=1149+11.3*side
      box(bx,Y+5.23,356.78,2.1,4.48,.15,'#9a3021')
      box(bx,Y+7.4,356.57,2.72,.2,.28,gold)
      part('maple',bx,Y+5.56,356.64,1.51,1.55,.19,gold)
      tower(1149+side*10,370,Y,4.12,21,true)
      for(const z of [359,380])tower(1149+side*19,z,Y,3.18,13.6,true)
      box(1149+side*19,Y+4,369.5,2.2,8,21,stone)
      for(let i=0;i<11;i++)box(1149+side*19,Y+8.5,359+2*i,2.4,1.1,1.1,trim)
      tower(1149+side*5.2,356,Y,2.58,11,false)
      for(let j=0;j<3;j++){
        const x=1149+side*(6+j*3.45)
        part('arch',x,Y+7.4,362.4,1.55,3.56,.44,glass)
        box(x,Y+7.4,362.15,1.9,.24,.5,trim)
      }
    }
    for(const z of [358,381]){
      box(1149,Y+3.8,z,38,7.6,2,stone)
      box(1149,Y+1,z,38,2,2.35,base)
      box(1149,Y+7.35,z,38,.55,2.4,trim)
      for(let i=-9;i<=9;i++)box(1149+i*2,Y+8,z,1.12,1.2,2.17,stone)
    }
    for(let i=-3;i<=3;i++){
      box(1149+i*1.83,Y+12.65,362.5,1.1,1.3,1,stone)
    }
    box(1149,Y+5,356.3,9,10,2,stone)
    for(const [w,h,z,c] of [[6.3,8,355.22,trim],[5.5,7.6,355.05,base],[4.7,7.1,354.88,iron],[4.18,6.78,354.71,oak]]){
      part('arch',1149,Y,z,w,h,.32,c)
    }
    for(let j=-3;j<=3;j++)box(1149+j*.56,Y+3,354.5,.075,6-Math.abs(j)*.21,.09,wood)
    for(const side of [-1,1]){
      for(const v of [1.25,4.6])box(1149+side*1.1,Y+v,354.43,1.8,.22,.15,iron)
      part('ball',1149+side*.48,Y+2.8,354.34,.16,.16,.16,gold)
      for(let j=0;j<4;j++)box(1149+side*(8.5+j*2.35),Y+4.7,356.95,.35,1.5,.19,glass)
    }
    part('maple',1149,Y+9,355.18,1.85,1.85,.2,copper)
    for(let i=0;i<4;i++)box(1149,Y-.46+i*.12,352.6+i*.56,7-i*.45,.45,.65,trim)
  },1149,370)
  function lantern(x,y,z){
    box(x,y,z,.57,.81,.57,'#ffd162')
    box(x,y-.47,z,.71,.15,.71,iron)
    part('roof',x,y+.62,z,.66,.49,.66,iron)
    for(const i of [-1,1])for(const j of [-1,1])box(x+i*.27,y,z+j*.27,.06,.85,.06,iron)
  }
  // Follow the shelf, leaving a gateway aligned to the top switchback.
  const fence=[[1143,330],[1136,325],[1110,327],[1105,342],[1106,369],[1115,389],
    [1124,403],[1142,411],[1176,410],[1197,398],[1203,382],[1219,379],[1219,334],
    [1200,331],[1182,339],[1167,339],[1155,330]]
  for(let i=1;i<fence.length;i++){
    const [x,z]=fence[i-1],[u,v]=fence[i],dx=u-x,dz=v-z,len=Math.hypot(dx,dz)
    const n=Math.ceil(len/6),a=-Math.atan2(dz,dx)
    for(let j=0;j<=n;j++){
      const px=x+j*dx/n,pz=z+j*dz/n,y=ground(px,pz)
      if(j<n||i===fence.length-1){
        box(px,y+1,pz,.66,2.75,.66,base,a)
        box(px,y+2.4,pz,.88,.23,.88,trim,a)
        if(j%3===0)lantern(px,y+3.07,pz)
        else part('roof',px,y+2.78,pz,.63,.58,.63,copper,a)
      }
      if(j===n)break
      const ex=px+dx/n,ez=pz+dz/n,end=ground(ex,ez)
      for(const h of [.54,1.8])beam([px,y+h,pz],[ex,end+h,ez],.17,wood)
      const mx=(px+ex)/2,mz=(pz+ez)/2,my=(y+end)/2
      for(const sign of [-1,1])beam([mx,my+.55,mz],[mx+sign*dx/n*.45,my+1.8,mz+sign*dz/n*.45],.097,oak)
      part('maple',mx,my+1.43,mz,1.26,1.26,.14,pick([copper,gold,'#aa3323']),a)
    }
  }
  for(const x of [1143,1155]){
    box(x,83.35,330,1.65,5.9,1.65,stone)
    box(x,86.23,330,2.1,.46,2.1,trim)
    part('roof',x,87.14,330,1.84,1.67,1.84,copper)
    pennant(x,87.86,330,.62)
  }
  box(1149,86.1,330,12,.53,.62,wood)
  for(let i=-8;i<=8;i++){
    const x=1149+i*.66,y=85.22+.61*Math.cos(i*.78)
    part('maple',x,y,329.66,.87,.87,.13,i%2?gold:copper)
    beam([x,86.1,330],[x,y,329.69],.043,wood)
  }

  function cottage(x,z,roofColor){
    const y=ground(x,z)+.28
    box(x,y-.57,z,10.5,1.65,8.5,base)
    box(x,y+2.84,z,10,5.6,8,'#e6bf82')
    part('gable',x,y+5.64,z,10,4,8,cream)
    box(x+2.77,y+7.83,z+1,1.4,4.65,1.3,base)
    box(x+2.77,y+10.1,z+1,1.69,.42,1.56,stone)
    for(const v of [.52,3.47,5.56])box(x,y+v,z,10.25,.28,8.28,wood)
    for(const side of [-1,1]){
      box(x+side*2.78,y+7.54,z,7.33,.54,9.84,roofColor,0,0,-side*.674)
      for(let j=0;j<7;j++)box(x+side*(.45+.84*j),y+9.76-j*.67,z,.18,.17,9.9,wood)
      for(const end of [-1,1]){
        box(x+4.92*side,y+2.9,z+end*3.97,.37,5.85,.37,wood)
        box(x+side*3.12,y+2.08,z+end*4.05,1.88,2,.25,wood)
        for(const k of [-1,1])box(x+side*3.12+.39*k,y+2.08,z+end*4.21,.63,1.55,.14,'#f5a433')
        box(x+side*3.12,y+2.04,z+end*4.34,1.9,.16,.12,wood)
      }
      for(const end of [-1,1]){
        box(x+side*2.21,y+4.54,z+end*4.05,3.99,.22,.21,wood,0,0,side*.52)
        box(x+side*3.93,y+4.54,z+end*4.05,.23,2.02,.22,wood)
        box(x+side*1.26,y+6.75,z+end*4.06,.21,2.28,.22,wood)
      }
      for(let k=-1;k<=1;k++)box(x+side*5,y+2.86,z+2.1*k,.28,5.7,.28,wood)
    }
    part('arch',x,y,z-4.1,2.32,3.32,.3,wood)
    part('arch',x,y+.06,z-4.26,1.79,2.96,.2,oak)
    part('arch',x,y+5.88,z-4.05,1.37,1.86,.25,wood)
    part('arch',x,y+6,z-4.19,1,1.39,.15,'#ffbd59')
    box(x,y+.06,z-4.84,3,.37,1.58,stone)
    lantern(x+1.6,y+2.67,z-4.5)
  }
  function manor(x,z,angle,roofColor,style='round',scale=1){
    building(x,z,angle,()=>{
      const y=ground(x,z)+.28
      if(scale!==1)frame.multiply(new T.Matrix4().makeTranslation(x,y,z))
        .multiply(new T.Matrix4().makeScale(scale,scale,scale))
        .multiply(new T.Matrix4().makeTranslation(-x,-y,-z))
      cottage(x,z,roofColor)
      const u=x-4.35,v=z-3.21
      if(style==='round'){
        roundBay(u,y,v,roofColor)
      }else{
        // A projecting timber wing under either a hipped tower or a second gable.
        const tall=style==='tower',h=tall?9.4:5.35
        box(u,y+h/2-.24,v,4.4,h+.48,5,cream)
        for(const level of [.38,3.25,h-.25])box(u,y+level,v,4.62,.3,5.21,wood)
        for(const side of [-1,1]){
          box(u+side*2.09,y+h/2,v,.31,h,5.18,wood)
          for(const level of (tall?[1,4,6.68]:[1])){
            part('arch',u+side*.85,y+level,v-2.56,1.23,1.91,.17,wood)
            part('arch',u+side*.85,y+level+.1,v-2.66,.89,1.64,.1,gold)
          }
        }
        if(tall){
          part('roof',u,y+h+1.74,v,4.05,3.66,4.4,roofColor)
          part('ball',u,y+h+3.62,v,.24,.41,.24,gold)
        }else{
          part('gable',u,y+h,v,4.48,2.9,5,cream)
          for(const side of [-1,1])box(u+side*1.26,y+h+1.38,v,4.24,.35,6.05,roofColor,0,0,-side*.88)
          box(u,y+h+1.3,v-2.53,.23,2.69,.19,wood)
          part('maple',u,y+4.27,v-2.59,1.37,1.37,.23,copper)
        }
      }
      porch(x,y,z,roofColor)
    })
  }
  function roundBay(u,y,v,roofColor){
      round(u,y+3.26,v,2,7.52,2,stone)
      for(const h of [.42,3.6,6.84])round(u,y+h,v,2.12,.25,2.12,wood)
      for(const h of [1.28,4.24])for(const a of [-1.3,-.49,.32]){
        part('arch',u+Math.sin(a)*2,y+h,v-Math.cos(a)*2,.81,1.83,.18,wood,-a)
        part('arch',u+Math.sin(a)*2.1,y+h+.13,v-Math.cos(a)*2.1,.54,1.47,.12,gold,-a)
      }
      part('spire',u,y+9.08,v,2.49,4.27,2.49,roofColor)
      part('ball',u,y+11.34,v,.21,.36,.21,gold)
  }
  function porch(x,y,z,roofColor){
      for(const side of [-1,1]){
        round(x+side*1.43,y+1.8,z-5.73,.16,3.6,.16,wood)
        box(x+side*.9,y+4.03,z-5.05,2.21,.24,2.83,roofColor,0,0,-side*.45)
        box(x+side*2,y+4.59,z-4.1,.22,1.83,.22,wood)
      }
      part('maple',x,y+3.65,z-4.29,.68,.7,.18,gold)
      box(x,y-.12,z-6.02,3.42,.32,.88,trim)
      box(x,y-.29,z-6.69,3.8,.32,.61,base)
  }
  shapes.spire=new T.ConeGeometry(1,1,32)
  manor(1116,337,-pi/2,'#944629')
  manor(1115,353,-pi/2,'#56514c','tower')
  manor(1117,369,-pi/2,'#904129')
  manor(1133,334,pi,'#626344','gable')
  manor(1218,231,pi/2,'#994327','gable',.73)
  manor(1218,253,pi/2,'#586044','round',.77)
  manor(1217,275,pi/2,'#69504a','tower',.71)
  // A single landmark boulder separates the manors from the orchard.
  shapes.boulder=new T.DodecahedronGeometry(1)
  part('boulder',1121,82.3,384,6.8,5.63,5.84,'#776951',.7,.14,.2)
  part('boulder',1124,81.4,381,4.39,3.64,4.5,'#988873',.8)
  for(let i=0;i<9;i++){
    const a=i*2.4
    part('fruit',1121+4.9*Math.cos(a),81.54,384+5.2*Math.sin(a),1.61,.92,1.33,'#708039')
  }
  function stall(x,z,side,color,wares){
    const y=ground(x,z)+.12
    for(const dx of [-1,1])for(const dz of [-1,1])box(x+dx*1.8,y+1.72,z+dz*2.8,.22,4.52,.22,wood)
    box(x+side*1.1,y+.55,z,1.65,1.48,5.82,wood)
    for(let j=-5;j<=5;j++){
      box(x+side*1.95,y+.68,z+j*.52,.11,1.22,.505,[oak,'#aa6736','#87461e'][(j+5)%3])
    }
    for(const level of [.18,1.16])box(x+side*2.03,y+level,z,.12,.14,5.92,wood)
    for(const end of [-1,1]){
      beam([x-2.54,y+3.89+side*.48,z+end*3],[x+2.54,y+3.89-side*.48,z+end*3],.1,wood)
      beam([x+side*1.8,y+2.52,z+end*2.8],[x+side*.72,y+3.72,z+end*2.8],.1,oak)
    }
    box(x+side*1.1,y+1.35,z,1.89,.21,6,wood)
    // Each merchant has one continuous dyed canvas with a hand-knotted hem.
    part('linen',x,y+3.98,z,5.3,.15,6.41,color,0,0,-side*.19)
    part('fringe',x+side*2.52,y+3.24,z,.14,.59,6.41,color)
    for(let i=0;i<92;i++){
      const u=x+side*2.56,v=z+(i-45.5)*.069
      const l=.115+.041*Math.sin(i*1.48)
      beam([u,y+2.98,v],[u+side*.024,y+2.98-l,v+.018*Math.sin(i)],.013,color)
    }
    for(let i=-1;i<=1;i++){
      box(x+side*1.12,y+1.49,z+i*1.84,1.45,.29,1.7,base)
      for(let k=0;k<9;k++)part('ball',x+side*(.68+.41*(k%3)),y+1.75,z+i*1.84+.46*(Math.floor(k/3)-1),.22,.23,.23,wares[i+1])
    }
    // Aproned stallholder facing the central lane.
    const a=x-side*.55
    part('round',a,y+.77,z,.41,1.52,.45,color)
    box(a+side*.34,y+.99,z,.14,1.06,.58,cream)
    part('ball',a,y+1.91,z,.37,.45,.36,side>0?'#ac653f':'#cd8960')
    for(const sign of [-1,1]){
      part('ball',a+side*.35,y+1.94,z+sign*.13,.03,.04,.028,'#291e19')
      part('ball',a,y+1.88,z+sign*.35,.072,.097,.047,'#b57551')
    }
    part('ball',a+side*.366,y+1.86,z,.05,.065,.045,'#bd7951')
    for(let j=0;j<15;j++){
      const t=(j-7)*.24
      part('fruit',a-side*.33*Math.cos(t),y+1.98,z+.33*Math.sin(t),.065,.24+.05*Math.sin(j),.068,j%2?wood:'#48291a')
    }
    round(a,y+2.21,z,.53,.14,.53,wood)
    round(a,y+2.39,z,.36,.32,.36,oak)
    for(const s of [-1,1]){
      beam([a,y+1.39,z+s*.39],[a+side*.66,y+1.49,z+s*.51],.139,color)
      part('ball',a+side*.73,y+1.49,z+s*.5,.13,.13,.13,'#bd7951')
    }
    lantern(x+side*1.78,y+2.74,z-2.81)
  }
  stall(1151,355,-1,'#bf511c',['#d93016','#efa618','#93a62e'])
  stall(1151,364,-1,'#dda235',['#955e3d','#ecb655','#ae4a20'])
  stall(1151,373,-1,'#832638',['#c44a20','#ee9748','#ac3842'])
  function appleTree(x,z){
    const y=ground(x,z)
    beam([x,y-.23,z],[x,y+3.72,z],.38,wood)
    const green=pick(['#829332','#718a27','#9b9927','#69833b'])
    for(let i=0;i<5;i++){
      const a=i*2.4,r=i===4?0:1.45,h=y+(i===4?5.6:3.57+rand())
      const u=x+Math.cos(a)*r,v=z+Math.sin(a)*r
      beam([x,y+1.47,z],[u,h,v],.18,wood)
      part('ball',u,h,v,2.1,1.94,2.11,green,a)
      for(let j=0;j<8;j++){
        const t=j*2.4,b=rand()*1.32-.98,d=2.04*Math.cos(b)
        part('fruit',u+Math.cos(t)*d,h+1.94*Math.sin(b),v+Math.sin(t)*d,.245,.26,.245,pick(['#cd1f13','#a71611','#f74a1e']))
      }
    }
    for(let i=0;i<5;i++){
      const u=x+rand()*5-2.5,v=z+rand()*5-2.5
      part('fruit',u,ground(u,v)+.19,v,.22,.21,.22,'#cd3016')
    }
  }
  // The lane through the orchard lines up with the market walk.
  for(const x of [1131,1138,1150,1157,1164])for(let j=0;j<4;j++)appleTree(x,384+j*7)
  function rail(x,z,u,v){
    const n=Math.ceil(Math.hypot(u-x,v-z)/5)
    for(let i=0;i<=n;i++){
      const a=x+(u-x)*i/n,b=z+(v-z)*i/n,y=ground(a,b)
      box(a,y+.64,b,.27,1.77,.27,wood)
      if(i===n)break
      const c=a+(u-x)/n,d=b+(v-z)/n
      for(const h of [.48,1.2])beam([a,y+h,b],[c,ground(c,d)+h,d],.118,oak)
    }
  }
  rail(1127,380,1141,380);rail(1147,380,1168,380)
  rail(1127,380,1127,404);rail(1168,380,1168,408)
  rail(1127,404,1141,408);rail(1141,408,1168,408)
  for(let k=0;k<3;k++){
    const x=1150+k*2.1,z=381,y=ground(x,z)
    box(x,y+.43,z,1.9,.96,1.66,oak)
    for(let j=0;j<12;j++)part('fruit',x-.67+j%4*.44,y+.95,z-.48+Math.floor(j/4)*.47,.26,.25,.25,pick(['#ba2713','#e44716']))
  }
  // Road edging, planted beds and barrels give the lanes a human scale.
  for(const side of [-1,1]){
    for(let j=0;j<38;j++){
      const x=1155+j*.68,z=346+Math.min(1,j/30)*9+side*(3.5+.12*rand())
      box(x,ground(x,z)+.035,z,.67,.19,.46,pick([base,stone,trim]),rand()*.2)
    }
  }
  for(const [x,z] of [[1137,340],[1129,340],[1134,363],[1161,368],[1176,371],[1176,339]]){
    const y=ground(x,z)
    box(x,y+.28,z,3.7,.68,1.06,oak)
    for(const level of [.16,.55])box(x,y+level,z,3.77,.1,1.12,wood)
    for(let j=0;j<10;j++){
      const u=x-1.6+.35*j
      part('ball',u,y+.77,z,.46,.41,.47,'#57722f')
      part('ball',u,y+1.08,z+rand()*.39-.2,.29,.27,.28,pick([gold,'#be3c19','#ff8d19']))
    }
  }
  for(const [x,z] of [[1122,343],[1121,359],[1123,375],[1154,357],[1154,371],[1137,382]]){
    const y=ground(x,z)
    round(x,y+.68,z,.65,1.42,.65,oak)
    for(const h of [.2,1.18])round(x,y+h,z,.68,.14,.68,iron)
  }
  // A clear walking strip between merchant stock and the lamp posts.
  function crate(x,z,a,y=ground(x,z)){
    building(x,z,a,()=>{
      for(let i=0;i<5;i++){
        const h=y+.14+i*.26,c=[oak,'#a36a3e','#915930'][i%3]
        for(const s of [-1,1]){
          box(x,h,z+s*.75,1.67,.24,.085,c)
          box(x+s*.8,h,z,.085,.24,1.5,c)
        }
        box(x-.67+i*.335,y+1.33,z,.316,.11,1.55,c)
      }
      for(const s of [-1,1]){
        for(const k of [-1,1]){
          box(x+s*.79,y+.7,z+k*.76,.17,1.42,.18,wood)
          part('fruit',x+s*.79,y+1.26,z+k*.86,.043,.043,.046,iron)
        }
        box(x,y+.7,z+s*.81,1.82,.155,.114,oak,0,0,s*.64)
        box(x+s*.855,y+.7,z,.11,1.85,.15,oak,1.0)
      }
    })
  }
  for(const [x,z,a] of [[1140.4,349,.2],[1139.86,351,-.15],[1148.1,376,.19],
    [1155,350,.41],[1156.8,351,.21],[890,131,.37],[922,469,-.36],[921,471,.08]])crate(x,z,a)
  crate(1140.4,349,.06,ground(1140.4,349)+1.41)
  for(const [x,z] of [[824.9,135],[832.7,119],[844,102],[862.5,104],[848,151],[891,130],[1140.6,359],[1140.5,373],[1158,351.6],[1172,349.7],
    [1129.5,364],[857,131],[888.2,127.4],[899,138.4],[903,447],[918,457],[925,462]]){
    const y=ground(x,z)
    for(const [h,r,l] of [[.22,.32,.57],[.63,.21,.32],[2.46,.095,3.68],[4.23,.22,.2],[4.42,.31,.14]])
      round(x,y+h,z,r,l,r,iron)
    lantern(x,y+4.93,z)
    for(const side of [-1,1]){
      beam([x,y+4.1,z],[x+side*.68,y+4.59,z],.055,iron)
      beam([x+side*.68,y+4.59,z],[x+side*.28,y+4.59,z],.047,iron)
    }
    part('ball',x,y+5.74,z,.093,.14,.093,gold)
  }
  buildTowns({part,beam,box,round,building,lantern,stall,ground})
  const closeShapes={
    joinery:easedBox(.035,4),slateCourse:easedBox(.023,5),wall:easedBox(.012,3),
    fitting:easedBox(.04,4),rod:new T.CylinderGeometry(1,1,1,48,3),
    fruit:new T.IcosahedronGeometry(1,3),ball:new T.IcosahedronGeometry(1,5),
    bay:new T.CylinderGeometry(1,.92,1,96,5),drum:new T.CylinderGeometry(1,1,1,192,8)
  }
  for(const [kind,items] of Object.entries(batches)){
    const finishes={plaster:'plaster',ivy:'leaf',blossom:'linen',hip:'shingle',bay:'masonry',swept:'plaster',slateCourse:'slate',witchRoof:'shingle',leaded:'glass',linen:'linen',fringe:'linen',flag:'linen',door:'boards',wall:'masonry',drum:'masonry',
      wool:'wool',joinery:'wood',box:'wood',gable:'wood',rod:'wood',arch:'wood',tile:'wood',
      dome:'metal',fitting:'metal',shingle:'shingle',roof:'shingle',spire:'shingle'}
    const mat=finish(finishes[kind]||'stone',kind==='drum'||kind==='rod'||kind==='bay')
    if(kind==='ivy'||kind==='blossom'){mat.side=T.DoubleSide;mat.bumpScale=.028}
    if(kind==='leaded'){
      mat.emissive.setHex(0xff9e32)
      mat.emissiveIntensity=1.55
      mat.emissiveMap=mat.map
      mat.roughness=.23
    }
    if(kind==='lamp'||kind==='window'){
      mat.roughness=.24;mat.bumpScale=.008
      mat.emissive.setHex(kind==='lamp'?0xffae43:0x6a350c)
      mat.emissiveIntensity=kind==='lamp'?.89:.23
    }
    const sections=new Map()
    for(const item of items){
      const e=item[0].elements
      const key=Math.floor(e[12]/24)*100+Math.floor(e[14]/24)
      if(!sections.has(key))sections.set(key,[])
      sections.get(key).push(item)
    }
    for(const section of sections.values()){
      const instances=new T.InstancedMesh(shapes[kind],mat,section.length)
      section.forEach(([m,c],i)=>{instances.setMatrixAt(i,m);instances.setColorAt(i,c)})
      instances.castShadow=true;instances.receiveShadow=true
      fineMesh(instances,closeShapes[kind],29)
      group.add(instances)
    }
  }
}
