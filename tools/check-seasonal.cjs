// Run with node tools/check-seasonal.cjs Liora
const fs = require('node:fs')
const assert = require('node:assert/strict')
for (const name of process.argv.slice(2)) {
  const id = name.toLowerCase()
  const b = fs.readFileSync('game/characters/'+id+'/'+id+'.glb')
  const n = b.readUInt32LE(12)
  const g = JSON.parse(b.toString('utf8',20,20+n))
  const animation = g.animations[0]
  assert.equal(b.readUInt32LE(8),b.length)
  function read(index) {
    const a = g.accessors[index], view = g.bufferViews[a.bufferView]
    const size = {SCALAR:1,VEC3:3,VEC4:4}[a.type]
    assert.equal(a.componentType,5126)
    assert(!view.byteStride || view.byteStride===4*size)
    return new Float32Array(b.buffer,b.byteOffset+28+n+(view.byteOffset||0)+(a.byteOffset||0),a.count*size)
  }
  for (const c of animation.channels) {
    const s = animation.samplers[c.sampler]
    const v = read(s.output)
    const k = c.target.path==='rotation'?4:3
    assert.equal(read(s.input).at(-1),6)
    assert(v.every(Number.isFinite))
    for (let j=0;j<k;j++) assert(Math.abs(v[j]-v[v.length-k+j])<.0001)
  }
  assert(g.skins[0].joints.length<=40)
  if(name==='Evangeline'){
    const wings=g.nodes.map((node,i)=>/^(upper|lower)Wing-?1$/.test(node.name)?i:-1).filter(i=>i>=0)
    assert.equal(wings.length,4)
    for(const i of wings){
      const c=animation.channels.find(c=>c.target.node===i && c.target.path==='rotation')
      assert(c && new Set(read(animation.samplers[c.sampler].output)).size>10)
    }
    const film=g.materials.find(m=>m.name==='Wing membrane')
    assert(film.doubleSided && film.alphaMode==='BLEND')
    assert(film.pbrMetallicRoughness.baseColorTexture)
    const scale=g.nodes.find(node=>node.name===name && node.scale).scale[0]
    assert(Math.abs(1.84*scale-.26)<.001)
  }
  const head = g.skins[0].joints.findIndex(i=>g.nodes[i].name==='head')
  const ears = new Set()
  let count=0
  for(const part of g.meshes[0].primitives){
    const a=part.attributes
    for(const key of ['POSITION','NORMAL','WEIGHTS_0'])assert(read(a[key]).every(Number.isFinite))
    const w=read(a.WEIGHTS_0)
    const material=g.materials[part.material].name
    if(name==='Slyren'||name==='Theron'){
      const hair=material.startsWith('Copper fiber')
      const fur=name==='Slyren' && ['Cream fur','Guard hairs','Russet fur'].includes(material)
      if(hair||fur){
        const pos=read(a.POSITION)
        const joints=g.accessors[a.JOINTS_0], view=g.bufferViews[joints.bufferView]
        const start=28+n+view.byteOffset+(joints.byteOffset||0)
        const size=joints.componentType===5121?1:2
        for(let i=0;i<joints.count;i++){
          if(fur && pos[i*3+1]<1.6)continue // Tail
          assert.equal(b.readUIntLE(start+i*4*size,size),head,material)
          assert.equal(w[i*4],1,material)
          if(fur)ears.add(Array.from(pos.subarray(i*3,i*3+3)).join(','))
        }
      }
    }
    for(let j=0;j<w.length;j+=4)assert(Math.abs(w[j]+w[j+1]+w[j+2]+w[j+3]-1)<.001)
    count+=w.length/4
  }
  if(name==='Slyren'){
    assert(ears.size>0)
    for(const v of ears){
      const [x,y,z]=v.split(',')
      assert(ears.has([-x,y,z].join(',')),'Unpaired ear vertex')
    }
    console.log('Mirrored ear positions verified',ears.size)
  }
  const page=fs.readFileSync('source-art/characters/'+name+'.html','utf8')
  new Function(page.split('<script>')[1].split('</script>')[0])
  assert(page.includes(b.toString('base64')))
  console.log(name,count,'weighted vertices,',g.images.length,'maps,',animation.channels.length,'looping channels')
}
