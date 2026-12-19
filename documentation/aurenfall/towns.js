// Town facades use the same exterior details and instanced geometry as the citadel.
function buildTowns({part,beam,box,round,building,lantern,stall,ground}){
  const pi=Math.PI,oak='#80451f',beamWood='#49281b',honey='#d9984c',cream='#f4dfb4',
    stone='#958370',slate='#364754',water='#509ba2',shutter='#843527',gold='#ffbb45'
  function windowBay(x,y,z,forest){
    const c=forest?beamWood:shutter
    part('arch',x,y,z,1.89,2.24,.25,c)
    part('leaded',x,y+.14,z-.13,1.44,1.89,.17,gold)
    box(x,y+1,z-.26,.1,1.78,.1,c)
    box(x,y+1.23,z-.26,1.62,.12,.1,c)
    box(x,y,z-.18,2.16,.18,.53,forest?honey:cream)
    box(x,y+.63,z-.258,1.51,.046,.08,c)
    for(const sign of [-1,1]){
      box(x+sign*.34,y+.86,z-.253,.035,1.36,.065,c)
    }
    if(!forest)for(const s of [-1,1])box(x+s*1.18,y+.9,z,.48,1.7,.22,shutter)
  }
  function entrance(x,y,z,forest){
    part('arch',x,y,z,2.8,3.6,.22,forest?beamWood:stone)
    part('arch',x,y+.07,z-.16,2.14,3.18,.17,forest?oak:shutter)
    box(x+.68,y+1.4,z-.275,.27,.54,.064,'#40322a')
    part('ball',x+.68,y+1.4,z-.3,.12,.12,.12,gold)
    box(x,y+.09,z-.62,3.3,.31,1.48,stone)
    for(const dy of [.59,2.01]){
      box(x-.69,y+dy,z-.278,.65,.11,.045,'#40322a')
      for(const dx of [-.89,-.47])part('fruit',x+dx,y+dy,z-.31,.038,.038,.03,'#c8924a')
    }
    for(let i=0;i<9;i++){
      const a=(i+.5)*pi/9
      box(x+1.26*Math.cos(a),y+2.44+1.01*Math.sin(a),z-.145,.31,.43,.17,forest?oak:stone,0,0,a)
    }
    lantern(x-1.8,y+2.6,z-.39)
  }
  function innSign(x,y,z){
    box(x,y,z,4.2,1.4,.31,beamWood)
    for(const s of [-1,1])box(x+s*1.87,y,z-.19,.11,1.12,.1,gold)
    // Bed pictogram
    box(x,y-.12,z-.2,2.24,.33,.15,cream)
    box(x-.71,y+.17,z-.2,.58,.24,.15,cream)
    for(const s of [-1,1])box(x+s*1.13,y-.06,z-.2,.15,.92,.15,gold)
  }
  // Copperwood cottages share a curved gable profile with the slate courses.
  const timber='#392922',footing='#928677'
  const slateRoofs=['#495949','#3c5754','#637549','#914535','#b16b30','#495775','#743443']
  function casement(x,y,z,planter=true){
    part('arch',x,y,z,1.94,2.4,.23,timber)
    part('leaded',x,y+.18,z-.13,1.53,2.01,.1,'#e09e4d')
    box(x,y+1.15,z-.21,.073,2,.074,timber)
    box(x,y+1.46,z-.21,1.58,.092,.08,timber)
    box(x,y+.06,z-.17,2.22,.17,.55,oak)
    for(const side of [-1,1]){
      box(x+side*.86,y+.78,z-.139,.084,1.43,.086,oak)
      box(x+side*.74,y-.135,z-.21,.143,.31,.27,timber)
      part('fruit',x+side*.74,y-.12,z-.351,.038,.038,.022,'#bd8447')
    }
    if(!planter)return
    box(x,y-.09,z-.36,2.03,.32,.46,beamWood)
    for(const offset of [-.78,.78]){
      box(x+offset,y-.09,z-.598,.08,.34,.029,'#45342b')
      for(const dy of [-.1,.1])part('fruit',x+offset,y-.09+dy,z-.62,.025,.025,.019,honey)
    }
    for(let j=0;j<15;j++){
      const u=x+.139*(j-7),v=z-.48+.1*Math.cos(j)
      for(const side of [-1,1])part('ivy',u+side*.042,y+.068+.065*Math.sin(j),v,.134,.233,.118,
        j%2?'#809044':'#506730',.4*Math.sin(j),-.48,side*.82)
      if(j%3){
        const h=y+.21+.1*Math.sin(j)
        part('blossom',u,h,v-.15,.143,.13,.143,j%2?'#ffb02e':'#ea582b',j*.23,-1.14)
        part('fruit',u,h+.031,v-.21,.047,.047,.047,'#ffcf51')
      }
      if(j%6===0)for(let k=0;k<4;k++)part('ivy',u+.09*Math.sin(k),y-.17*k,v-.16,.13,.18,.099,'#728339',0,.24,pi+.52*Math.sin(k*3.7))
    }
  }
  function gardenDetails(x,y,z,style){
    const side=style%2?1:-1
    const bx=x+side*3.53
    round(bx,y+.72,z-1.05,.59,1.4,.59,'#764321')
    for(const v of [.15,.41,1.14,1.4])round(bx,y+v,z-1.05,.62,.06,.62,'#382b20')
    for(let i=0;i<12;i++){
      const a=i*pi/6
      box(bx+Math.cos(a)*.58,y+.74,z-1.05+Math.sin(a)*.58,.026,1.35,.033,timber,-a)
    }
    for(let j=0;j<28;j++){
      const t=j/28,a=t*2.25
      const u=x-side*(1.58*Math.cos(Math.max(0,a-1))+.12*Math.sin(18*a))
      const v=y+.32+Math.min(1,a)*2.28+1.37*Math.sin(Math.max(a-1,0))
      for(let k=0;k<3;k++){
        const r=j*2.4+k
        part('ivy',u+.16*Math.cos(r),v+.19*Math.sin(r),z-.52-.12*Math.sin(r),.139,.192,.12,
          ['#67562b','#798142','#424723','#9e6526'][j%4],r*.2,0,r)
      }
    }
  }
  // Width, wall height, roof rise, depth and limewash for each cottage type.
  const cottages=[
    [16,8.3,9,8.6,'#f0d4a1'],
    [7.35,4.43,5.82,6.5,'#d6a86f'],
    [9.1,5.12,7.72,7.2,'#ead3ac'],
    [10.8,7.78,7.4,7.6,'#c78661'],
    [11.6,4.65,5.86,8.3,'#efe0bc'],
    [7.7,7.9,8.4,6.7,'#a7bc9b'],
    [9.5,6.3,8.9,7.9,'#e7b08f']
  ]
  function lodge(x,z,angle,style,inn=false){
    const y=ground(x,z),[w,h,rise,d,plaster]=cottages[inn?0:style]
    const roof=slateRoofs[inn?0:style],front=z-d/2
    const bayX=inn?5.42:w*.25+.58
    building(x,z,angle,()=>{
      part('wall',x,y+.71,z,w+.25,1.92,d+.24,footing)
      part('plaster',x,y+(h+1.42)/2,z,w,h-1.42,d,plaster)
      part('swept',x,y+h,z,w,rise,d,plaster)
      const slope=t=>y+h+rise*(1-1.45*t+.45*t*t)
      for(const s of [-1,1]){
        for(const end of [-1,1]){
          const face=z+end*(d/2+.065)
          box(x+s*(w/2-.15),y+h/2,face,.34,h+.2,.32,timber)
          box(x+s*1.52,y+h/2,face,.22,h,.22,timber)
          box(x+s*1.36,y+h+(slope(2.72/w)-y-h)/2,face,.19,slope(2.72/w)-y-h,.22,timber)
          beam([x+s*1.4,y+h+.07,face],[x+s*w*.365,y+h+1.03,face],.115,timber)
          for(let j=0;j<7;j++){
            const a=j/6,b=(j+1)/6
            beam([x+s*w*a/2,slope(a),face+end*.85],[x+s*w*b/2,slope(b),face+end*.85],.196,timber)
          }
        }
        // Overlap the eaves, varying the slate colour by course.
        for(let j=0;j<15;j++){
          const a=j/13,b=(j+1)/13,run=w*(b-a)/2,drop=slope(a)-slope(b)
          const col=new THREE.Color(roof).multiplyScalar(.91+.15*Math.sin(j*11+x))
          part('slateCourse',x+s*w*(a+b)/4,(slope(a)+slope(b))/2+.1,z,Math.hypot(run,drop)+.22,.215,d+1.8,col,0,0,-s*(Math.atan2(drop,run)-.078))
        }
        for(const k of [-1,1]){
          const face=x+s*w/2
          box(face,y+(h+1.4)/2,z+k*d*.23,.26,h-1.4,.24,timber)
          beam([face,y+1.54,z+k*d*.23],[face,y+h-.1,z],.14,timber)
        }
        for(const k of [-1,1]){
          const u=x+s*(w/2+.08),v=z+k*d*.31
          part('arch',u,y+1.74,v,1.52,2.27,.22,timber,s*pi/2)
          part('leaded',u+s*.13,y+1.89,v,1.24,1.95,.11,gold,s*pi/2)
          box(u+s*.2,y+1.74,v,.48,.15,1.76,timber)
        }
        casement(x+s*bayX,y+1.45,front-.17)
        if(h>7){
          casement(x+s*bayX,y+4.74,front-.17,false)
          if(s===1)box(x,y+4.16,z,w+.38,.24,d+.36,timber)
        }
        if(style===4){
          for(const k of [-1,1])box(x+s*bayX+k*1.24,y+2.39,front-.31,.44,1.94,.13,'#567052')
        }
      }
      for(const v of [1.42,h])box(x,y+v,z,w+.38,.3,d+.38,timber)
      beam([x,y+h+rise+.1,front-1.17],[x,y+h+rise+.1,z+d/2+1.17],.21,timber)
      box(x,y+h+rise*.7,front-.08,.26,rise*.62,.28,timber)
      casement(x,y+h+.31,front-.18)
      entrance(x,y,front-.27,true)
      gardenDetails(x,y,front,style)
      const stack=x+w*.29,cap=slope(.58)+2.23
      part('wall',stack,cap-2.24,z+1.75,1.13,4.5,1.26,footing)
      box(stack,cap,z+1.75,1.43,.29,1.55,timber)
      for(const k of [-1,1])round(stack+k*.28,cap+.37,z+1.75,.204,.68,.204,'#87452b')
      if(style%3===0||inn){
        const a=x+w*.49,b=z-.65,r=inn?2.22:1.68
        part('bay',a,y+h*.61,b,r,h*1.29,r,footing)
        for(const level of [.3,.86,1.23])round(a,y+h*level,b,r+.13,.26,r+.13,timber)
        for(let j=0;j<5;j++){
          const t=j*pi/4
          part('arch',a+r*Math.sin(t),y+h*.86,b+r*Math.cos(t),1.05,1.84,.23,timber,t)
          part('leaded',a+(r+.13)*Math.sin(t),y+h*.86+.13,b+(r+.13)*Math.cos(t),.77,1.5,.1,gold,t)
        }
        part('witchRoof',a,y+h*1.25,b,r*1.42,5.4,r*1.42,roof)
        part('ball',a,y+h*1.25+5.42,b,.17,.21,.17,gold)
      }
      if(inn){
        box(x,y+4,front-1.25,w+1,.34,3.15,roof,0,-.19)
        for(const offset of [-7,-3,3,7])round(x+offset,y+1.88,front-2.46,.19,3.8,.19,beamWood)
        innSign(x,y+5.56,front-.4)
      }
    })
  }
  for(const lot of [
    [848,116,pi+.45,2],[864,113,pi+.06,3],[883,114,pi-.21,5],
    [844,131,-pi/2-.13,1],[845,146,-pi/2+.12,4],[898,120,pi/2+.24,6],
    [878,148,.07,1,true],
    // The west lane bends north through a second group of cottages.
    [819,145,-1.4,6],[818,128,-1.64,3],[822,109,-1.88,1],
    [836,99,pi+.23,5],[854,88,pi+.15,6],[873,89,pi-.12,4],[893,93,pi-.39,2],
    [836,162,-.38,3],[854,166,.26,1],[903,153,.55,5]
  ])lodge(...lot)
  // Low stone well at the edge of the market green.
  const wx=861,wz=131,wy=ground(wx,wz)
  for(let row=0;row<3;row++)for(let k=0;k<14;k++){
    const a=(k+row*.5)*pi/7
    part('wall',wx+Math.sin(a)*1.61,wy+.16+.32*row,wz+Math.cos(a)*1.61,.72,.31,.51,stone,a)
  }
  round(wx,wy+.62,wz,1.42,.05,1.42,water)
  for(const sign of [-1,1]){
    box(wx+sign*1.59,wy+2,wz,.24,3.9,.26,timber)
    part('shingle',wx+sign*.99,wy+4.02,wz,2.58,.22,3.6,slateRoofs[1],0,0,-sign*.62)
  }
  beam([wx-1.99,wy+2.14,wz],[wx+1.99,wy+2.14,wz],.13,oak)
  beam([wx,wy+2.14,wz],[wx,wy+.61,wz],.037,honey)
  // Maplewick. Pale masonry, low hipped tile roofs, shutters and shaded arcades.
  function villa(x,z,angle,roof,inn=false){
    const y=ground(x,z),w=inn?20:10,h=inn?9:6.85,d=inn?9:8
    building(x,z,angle,()=>{
      box(x,y+h/2,z,w,h,d,cream)
      for(const s of [-1,1])box(x,y+h-.28,z+s*d/2,w+.25,.28,.32,beamWood)
      box(x,y+.29,z,w+.47,.86,d+.49,stone)
      for(const level of [3.75,h])box(x,y+level,z,w+.48,.33,d+.49,stone)
      const tile=new THREE.Color(roof).lerp(new THREE.Color('#71553f'),.55)
      part('hip',x,y+h+2.44,z,w+2,5.04,d+2,tile)
      box(x,y+h+4.99,z,(w+2)*.39,.27,(d+2)*.39,beamWood)
      part('wall',x+w*.33,y+h+3,z+1.58,1.18,5.23,1.24,stone)
      box(x+w*.33,y+h+5.67,z+1.58,1.45,.25,1.49,beamWood)
      for(const dx of (inn?[-5,5]:[0])){
        const u=x+dx,v=z-d*.43
        part('plaster',u,y+h+1.48,v,2.45,2.1,2.15,cream)
        part('gable',u,y+h+2.5,v,2.45,1.72,2.15,cream)
        for(const sign of [-1,1])part('shingle',u+sign*.69,y+h+3.32,v,2.48,.23,2.69,tile,0,0,-sign*.916)
        part('arch',u,y+h+.72,v-1.1,1.52,1.91,.24,beamWood)
        part('leaded',u,y+h+.85,v-1.24,1.26,1.62,.1,gold)
      }
      for(const sign of [-1,1]){
        for(const end of [-1,1]){
          box(x+sign*(w/2-.21),y+h/2,z+end*(d/2-.2),.66,h,.66,stone)
          for(const offset of inn?[4,7.7]:[3.22]){
            windowBay(x+sign*offset,y+.94,z+end*d/2,false)
            windowBay(x+sign*offset,y+4.15,z+end*d/2,false)
          }
        }
        for(const dz of [-1.72,1.72]){
          box(x+sign*w/2,y+5.21,z+dz,.28,1.81,1.62,shutter)
          box(x+sign*(w/2+.1),y+5.23,z+dz,.14,1.46,1.27,gold)
        }
      }
      const front=z-d/2
      entrance(x,y,front,false)
      box(x,y+3.83,front-.99,w+.45,.33,2.5,roof)
      for(const s of inn?[-9,-6,-2,2,6,9]:[-4.52,-1.8,1.8,4.52]){
        round(x+s,y+1.87,front-1.91,.21,3.74,.21,cream)
        round(x+s,y+.36,front-1.91,.34,.72,.34,stone)
      }
      if(inn){
        innSign(x,y+5.34,front-.34)
        // Clock turret above the inn's long tile roof.
        box(x,y+11.8,z,4.46,5.81,4.5,cream)
        part('roof',x,y+16.7,z,4.07,4.4,4.07,shutter)
        part('ball',x,y+19,z,.28,.43,.28,gold)
        for(const s of [-1,1]){
          part('round',x,y+12.79,z+s*2.26,1.36,.21,1.36,slate,0,pi/2)
          part('round',x,y+12.79,z+s*2.39,1.13,.12,1.13,cream,0,pi/2)
          for(const [dx,dy] of [[.56,.21],[0,.84]])beam([x,y+12.79,z+s*2.48],[x+dx,y+12.79+dy,z+s*2.48],.08,slate)
        }
      }else windowBay(x,y+4.15,front,false)
    })
  }
  villa(892,435,pi,'#ae522d')
  villa(908,434,pi,'#872f38')
  villa(924,435,pi,'#c07a2f')
  villa(888,451,-pi/2,'#992f27')
  villa(930,451,pi/2,'#b4682d')
  villa(913,479,0,'#7b2c31',true)
  for(const lot of [
    [890,408,pi+.23,'#78503a'],[909,406,pi-.08,'#81543a'],[929,410,pi-.34,'#643e34'],
    [946,420,pi/2+.27,'#866140'],[950,440,pi/2-.23,'#5a4c40'],
    [941,483,.26,'#995c3c'],[925,500,.32,'#714b39'],[901,501,-.16,'#865941']
  ])villa(...lot)
  // Fountain in the northern half of the square.
  round(909,12.08,450,6.7,.24,6.7,'#b29872')
  for(const [y,r,h,c] of [[12.4,4.12,.66,stone],[12.77,4.23,.25,cream],[12.95,3.81,.16,water],
    [13.89,.69,2.19,stone],[15,2,.38,cream],[15.25,1.75,.19,water],[15.86,.26,1.32,stone]]){
    round(909,y,450,r,h,r,c)
  }
  part('ball',909,16.63,450,.49,.49,.49,gold)
  for(let j=0;j<8;j++){
    const point=t=>[909+Math.cos(j*pi/4)*(1.6+t),15.38-2.4*t*t,450+Math.sin(j*pi/4)*(1.6+t)]
    for(let k=0;k<5;k++)beam(point(k/5),point((k+1)/5),.089,'#96d5d0')
  }
  // Split-rail sheep pen, with a closed gate facing the square.
  for(const sign of [-1,1]){
    for(let j=-6;j<=6;j+=3){
      for(const [x,z] of [[890+sign*6,466+j],[890+j,466+sign*6]])
        box(x,12.87,z,.31,1.86,.31,beamWood)
    }
    for(const h of [12.59,13.41]){
      box(890+sign*6,h,466,.2,.2,12,oak)
      box(890,h,466+sign*6,12,.2,.2,oak)
    }
  }
  beam([896,12.5,466],[896,13.54,469],.13,beamWood)
  for(const [x,z,a] of [[887,463,.4],[893,464,-.8],[889,468,1],[893,469,2.4]]){
    building(x,z,a,()=>{
      for(const i of [-1,1])for(const k of [-1,1])box(x+i*.32,12.46,z+k*.48,.18,.84,.18,slate)
      part('wool',x,13,z,.73,.74,1.07,'#fff4d4')
      part('ball',x,13.17,z-.94,.48,.53,.48,slate)
      for(const s of [-1,1])part('fruit',x+s*.47,13.43,z-.95,.26,.14,.16,slate)
    })
  }
  // Three stalls at each site, grouped along a single frontage.
  const stock=[['#c5361e','#f1ae26','#8b9b42'],['#be7235','#ead083','#8e552b'],['#71364b','#e69d29','#c44c19']]
  for(let j=0;j<3;j++){
    for(const [x,z,a,color] of [[869+j*8.3,129+Math.abs(j-1)*1.5,-pi/2+(j-1)*.16,['#c4561c','#e0a334','#842336'][j]],
      [906+j*7.1,465,pi/2,['#862634','#c57721','#ac3820'][j]]]){
      building(x,z,a,()=>stall(x,z,1,color,stock[j]))
    }
  }
}
