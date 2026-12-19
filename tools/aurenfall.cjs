// Run with Node and @napi-rs/canvas. Read the original, unmodified scene builders.
const fs=require('fs'), path=require('path'),vm=require('vm')
const root=path.resolve(process.argv[2]||'.','documentation/aurenfall')
const src=name=>fs.readFileSync(path.join(root,name+'.js'),'utf8')
const {createCanvas}=require('@napi-rs/canvas')
global.Path2D=require("@napi-rs/canvas").Path2D
global.document={createElement:()=>Object.assign(createCanvas(300,150),{style:{}}),getElementById:()=>({after(){}})}
global.THREE=require(path.join(root,'three.min.js'))
for(const name of ['materials','landscape','towns','citadel','library'])vm.runInThisContext(src(name),{filename:name})
fs.mkdirSync("builds",{recursive:true})
const world=new THREE.Scene(),height=buildAurenfall(world)
buildCitadel(world,height);buildLibrary(world);groundShade(world)
world.updateMatrixWorld()

// Godot builds a PackedScene from this intermediate file. Matrices use
// MultiMesh row order. Convert linear Three instance colors for sRGB input.
const out='game/world/regions/aurenfall'
fs.mkdirSync(out,{recursive:true})
const fd=fs.openSync('builds/aurenfall.tmp','w')
const data={meshes:[],batches:[],materials:[],lights:[]}
let offset=0
function pack(a){
 const bytes=Buffer.from(a.buffer,a.byteOffset,a.byteLength)
 fs.writeSync(fd,bytes);offset+=bytes.length
 return [offset-bytes.length,bytes.length]
}
const textures=new Map(), mats=new Map(), meshes=new Map()
function texture(t){
 if(!t)return ''
 if(textures.has(t))return textures.get(t)
 const name='surface_'+textures.size+'.png',img=t.image
 const c=createCanvas(img.width,img.height),ctx=c.getContext('2d')
 if(ArrayBuffer.isView(img.data)){const dst=ctx.createImageData(img.width,img.height);dst.data.set(img.data);ctx.putImageData(dst,0,0)}
 else ctx.putImageData(img.getContext("2d").getImageData(0,0,img.width,img.height),0,0)
 const pixels=ctx.getImageData(0,0,c.width,c.height).data
 if(!pixels.some((v,i)=>i%4===3&&v))throw Error('Empty texture '+name)
 fs.writeFileSync(out+'/'+name,c.toBuffer('image/png'))
 textures.set(t,name)
 return name
}
function material(m){
 if(mats.has(m))return mats.get(m)
 const i=data.materials.length
 data.materials.push({color:m.color.getHexString(),glow:m.emissive?.getHexString()||'000000',energy:m.emissiveIntensity||0,
  rough:m.roughness??1,metal:m.metalness||0,texture:texture(m.map),alpha:m.alphaTest||(m.transparent ? .35 : 0),repeat:m.map?.repeat.toArray()||[1,1]})
 mats.set(m,i);return i
}
function mesh(g,m){
 const id=g.uuid+m.uuid
 if(meshes.has(id))return meshes.get(id)
 const a=g.attributes,n=a.position.count
 if(!a.normal)g.computeVertexNormals()
 const idx=g.index?new Uint32Array(g.index.array):Uint32Array.from({length:n},(_,i)=>i)
 for(let j=0;j<idx.length;j+=3){let tmp=idx[j];idx[j]=idx[j+2];idx[j+2]=tmp}
 let uv=[],col=[]
 if(a.uv){const u=a.uv.array.slice();if(m.map?.flipY)for(let j=1;j<u.length;j+=2)u[j]=1-u[j];uv=pack(u)}
 if(a.color){
  const c=new THREE.Color(),v=new Float32Array(n*4)
  for(let j=0;j<n;j++){c.fromBufferAttribute(a.color,j).convertLinearToSRGB().toArray(v,j*4);v[j*4+3]=1}
  col=pack(v)
 }
 const i=data.meshes.length
 data.meshes.push({p:pack(a.position.array),n:pack(a.normal.array),uv,col,idx:pack(idx),mat:material(m)})
 meshes.set(id,i);return i
}
const details=new Map(detailMeshes.map(v=>[v.mesh,v]))
const mat4=new THREE.Matrix4(),color=new THREE.Color(),pos=new THREE.Vector3()
world.traverse(o=>{
 if(o.isPointLight){data.lights.push([o.getWorldPosition(pos).toArray(),o.color.getHexString(),o.distance]);return}
 if(!o.isMesh)return
 const detail=details.get(o),n=o.isInstancedMesh?o.count:1
 const row=new Float32Array(n*16)
 for(let i=0;i<n;i++){
  if(o.isInstancedMesh){o.getMatrixAt(i,mat4);mat4.premultiply(o.matrixWorld)}else mat4.copy(o.matrixWorld)
  if(o.instanceColor)o.getColorAt(i,color);else color.setScalar(1)
  const e=mat4.elements
  color.convertLinearToSRGB()
  row.set([e[0],e[4],e[8],e[12],e[1],e[5],e[9],e[13],e[2],e[6],e[10],e[14],color.r,color.g,color.b,1],i*16)
 }
 const name=o.name||o.parent.name||'Detail'
 if(!o.boundingSphere&&o.computeBoundingSphere)o.computeBoundingSphere()
 data.batches.push({name,radius:o.boundingSphere?.radius||0,mesh:mesh(o.geometry,o.material),fine:detail?mesh(detail.fine,o.material):-1,
  near:detail?.range||0,far:o.userData.detailRange||0,buffer:pack(row),shadow:o.castShadow})
})
fs.closeSync(fd)
fs.writeFileSync('builds/aurenfall.json',JSON.stringify(data))
console.log(data.meshes.length,data.batches.length,data.lights.length,offset)
