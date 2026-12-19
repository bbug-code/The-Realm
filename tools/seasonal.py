# Blender 4.3 --background --python tools/seasonal.py -- Liora
# Shared sculpt, cloth remeshing and animation derived from rowan_real.py.
import bpy, sys, os, random
from pathlib import Path
from math import *
from mathutils import Vector as V, Quaternion, Euler, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
root=Path(__file__).resolve().parents[1]
art=root/'source-art/characters'
name_arg=sys.argv[sys.argv.index('--')+1]
li=name_arg=='Liora'
fox=name_arg=='Slyren'
theron=name_arg=='Theron'
male=fox or theron
elf=name_arg=='Nerissa'
pixie=name_arg=='Evangeline'
characters={
 'Liora':(168,'Wyrkin','Summer','141125 211834 2D2243 392948 49365B 584369 76527B 403153 503B65','6258B1','45D9D7'),
 'Slyren':(184,'Wyrkin','Autumn','78665D A8998F D6CCC3 E8E0D6 F5EEE4 FBF8EE FFFFFF DFD4CB E1D9D1','D59A79','754839'),
 'Theron':(190,'Feyrin','Autumn','582619 762E17 9A411C B95121 CC622B D67C42 E59254 95391C AE4725','D59A79','195432'),
 'Nerissa':(154,'Elvarin','Spring','09291F 0B3929 104631 17563A 206143 37784C 549754 1B4D3B 2D674F','D59A79','966047'),
}
if pixie:
    # The original character sheet is Evangeline.png. Keep it separate from renders.
    height,people,season=26,'Pixie','Dreadful Forest'
    palette='321C1B 412622 533025 663D30 784A36 89583D A36E48 56322D 714433'
    complexion,cloth='DEA78A','FFF1E1'
else:
    height,people,season,palette,complexion,cloth=characters[name_arg]
out=root/'game/characters'/name_arg.lower()
out.mkdir(exist_ok=True)
random.seed(8)
verts=[]; faces=[]; mids=[]; weights=[]; mats=[]
def material(name,h,metal=0,rough=.56,glow=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    c=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    m.diffuse_color=c
    b=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',c),('Roughness',rough),('Metallic',metal),('Emission Color',c),('Emission Strength',glow)]: b.inputs[k].default_value=v
    mats.append(m);return len(mats)-1
skin=material('Honey',complexion)
rose=material('Ear blush','A85141')
lip=material('Rosewood','A23A3F')
pink=material('Lower lip','CA5B55')
ink=material('Lash','30151F')
hair=material('Auburn','70212A',0,.42)
copper=material('Burnished copper','A83624',0,.4)
shine=material('Cinnamon','CC5628')
wine=material('Cordovan','50222B')
leather=material('Oxblood leather','723427',0,.42)
gold=material('Antique gold','D49846',.69,.29)
light=material('Electrum','E7C57B',.56,.27)
green=material('Fir velvet','102E29')
jade=material('Juniper','1C4B40')
sage=material('Patina','4B9880')
linen=material('Unbleached silk','D8BE97')
amber=material('Marigold','E98C23')
rust=material('Russet','933119')
gem=material('Fire opal','FF7219',.25,.2,.28)
white=material('Pearl','FFF1DD')
iris=material('Malachite','218D77',.1,.28)
glint=material('Catchlight','FFFBE8',0,.3,.7)
leafmat=material('Maple flame','FF6817',0,.46,.55)
bone='root'
def vertex(p):
    verts.append(tuple(V(p)*.01))
    weights.append(bone(p) if callable(bone) else {bone:1})
    return len(verts)-1
def face(ids,m):
    faces.append(ids);mids.append(m)
fiber_uv={}
def grid(rows,m,wrap=True,cap=False,flip=False,across=False):
    ids=[[vertex(p) for p in r] for r in rows]
    if 'tones' in globals() and m in tones:
        width=rows[len(rows)//2] if not across else [r[len(r)//2] for r in rows]
        span=sum((V(a)-V(b)).length for a,b in zip(width,width[1:]))
        start=(len(verts)*.61803399)%1
        for i,row in enumerate(ids):
            for j,index in enumerate(row):
                u,v=i/(len(ids)-1),j/(len(row)-1)
                if not across:u,v=v,u
                fiber_uv[index]=(start+u*min(1,span/21),v)
    for i,(a,b) in enumerate(zip(ids,ids[1:])):
        for j in range(len(a)-int(not wrap)):
            k=(j+1)%len(a); f=[a[j],a[k],b[k],b[j]]
            face(f[::-1] if flip else f,m(i,j) if callable(m) else m)
    if cap:
        end_material=m(0,0) if callable(m) else m
        face(ids[0] if flip else ids[0][::-1],end_material)
        face(ids[-1][::-1] if flip else ids[-1],end_material)
def smooth(seq,n=3):
    r=[]
    for i in range(len(seq)-1):
        a,b,c,d=[seq[max(0,min(len(seq)-1,j))] for j in range(i-1,i+3)]
        for j in range(n):
            t=j/n
            r.append([y+.5*t*(z-x+t*(2*x-5*y+4*z-w+t*(3*(y-z)+w-x))) for x,y,z,w in zip(a,b,c,d)])
    return r+[seq[-1]]
def angles(n): return [tau*i/n for i in range(n)]
def loft(seq,m,n=36,steps=3,warp=None):
    rows=[]
    for z,x,y,w,d in smooth(seq,steps):
        rows.append([(x+w*sin(a),y-d*cos(a),z+(warp(a,z) if warp else 0)) for a in angles(n)])
    grid(rows,m,cap=True)
def oval(p,r,m,n=16,rot=(0,0,0)):
    mat=Euler(rot).to_matrix()
    grid([[V(p)+mat@V((r[0]*sin(a)*cos(b),-r[1]*cos(a)*cos(b),r[2]*sin(b))) for a in angles(n)] for b in [-1.569+3.138*i/(n//2) for i in range(n//2+1)]],m,cap=True)
def line(points,r,m,n=8,steps=3,flat=1):
    path=smooth([(*p,w) for p,w in zip(points,r if isinstance(r,list) else [r]*len(points))],steps)
    rows=[]; normal=V((0,-1,0))
    for i,p in enumerate(path):
        t=(V(path[min(i+1,len(path)-1)][:3])-V(path[max(i-1,0)][:3])).normalized()
        u=normal-t*normal.dot(t)
        if u.length<.01: u=t.orthogonal()
        normal=u.normalized(); v=t.cross(normal)
        rows.append([V(p[:3])+max(.005,float(p[3]))*(flat*normal*cos(a)+v*sin(a)) for a in angles(n)])
    grid(rows,m,cap=True)
def ring(x,y,z,w,d,r,m,warp=lambda a:0):
    line([(x+w*sin(a),y-d*cos(a),z+warp(a)) for a in angles(48)+[tau]],r,m,8,1)
def blade(p,q,width,m,vein=True):
    p,q=V(p),V(q);side=V((0,-1,0)).cross(q-p).normalized()
    rows=[]; ridge=[]
    for i in range(9):
        u=i/8; h=sin(pi*u)**.85*width
        c=p.lerp(q,u);c.y-=.32*h
        rows.append([c+side*h*j+V((0,abs(j)*.42*h,0)) for j in (-1,0,1)])
        ridge.append(c-V((0,.03,0)))
    grid(rows,m,False)
    if vein: line(ridge,.055,light,5,1)
def blend(a,b,f):
    f=min(1,max(0,f));return {a:1-f,b:f}
def body(p):
    return blend('root','chest',(p[2]-107)/20)
bones={'root':(None,(0,0,93),(0,0,112)),'chest':('root',(0,0,112),(0,0,145)),
       'head':('chest',(0,0,150),(0,0,174))}
import os
from pathlib import Path
import numpy as np
D=Path(os.environ['TEMP'])/'rowan-art'
vs=[];tex=[];groups={}
for l in (D/'base.obj').read_text().splitlines():
    if l.startswith('v '):vs.append(list(map(float,l.split()[1:])))
    if l.startswith('vt '):tex.append(list(map(float,l.split()[1:3])))
    if l.startswith('g '):grp=groups.setdefault(l.split()[1],[])
    if l.startswith('f '):grp.append([[int(v)-1 for v in x.split('/')[:2]] for x in l.split()[1:]])
vs=np.array(vs)*10
targets=[('caucasian-male-young',1)] if male else [('caucasian-female-young',.52),('african-female-young',.24),('asian-female-young',.24)]
if elf or theron or pixie:targets += [('l-ear-shape-pointed',1),('r-ear-shape-pointed',1)]
for fn,amount in targets:
    for l in (D/(fn+'.target')).read_text().splitlines():
        if l and l[0].isdigit():
            i,*v=l.split();vs[int(i)]+=np.array(v,float)*amount*10
vs=vs[:,[0,2,1]];vs[:,1]*=-1
def group(n):return vs[list(set(i for f in groups[n] for i,t in f))]
eye=group('joint-l-eye').mean(0)
vs-=np.array([0,eye[1],eye[2]-162])
eye=group('joint-l-eye').mean(0)

# Fit the adult head to the collar. Stretch the upper helix along a tapered ridge.
bone='head'
def bell(x,w):return exp(-(x/w)**2)
def transform(point):
    x,y,z=point
    if li:x*=1-.065*bell(z-156,4)
    if elf:x*=1-.09*bell(z-155,3)
    tip=0 if fox or li else max(0,(abs(x)-6.7)/1.48)**2*max(0,min(1,(z-159.3)/4.2))**2
    if pixie:
        tip*=.47
        x*=1+.041*bell(z-159,2.3)-.042*bell(z-154,1.7)
        y+=.47*bell(x,1.5)*bell(z-158,1.8)
        z+=.25*bell(abs(x)-1.9,.68)*bell(z-155.8,.82)
    if male:
        tip*=.74
        # Keep the mandibular corners wide and carry the chin forward.
        jaw=bell(z-154.35,2.65)*min(1,max(0,(9-y)/4))
        chin=bell(z-152.5,1.8)*bell(x,3.1)*min(1,max(0,(4-y)/3))
        f=min(1,max(0,(153-z)/3.5))*(1-.84*chin)
        x*=1-.20*f+(.142 if fox else .165)*jaw+.13*chin
        y=7.9+(y-7.9)*(1-.28*f)
        y-=.52*chin
        z-=.45*chin+.46*jaw*bell(abs(x)-5.3,2)
    side=1 if x>0 else -1
    x=1.05*x+side*tip*1.56
    if y<1 and abs(x)<3.9:
        z+=.33*bell(abs(x)-2.38,1.25)*bell(z-155.75,1)
    if z<149:
        x*=.79
        y=7.9+(y-7.9)*.73
    depth=(y-7.9)*1.05+tip*.23
    if z<151:depth=min(depth,4.5+.25*(z-149))
    if z<152 and depth>0:x*=.84
    z=162.4+1.055*(z-162)+tip*1.19
    # Pin the lobe, concha and scalp before shaping the upper helix.
    u=min(1,max(0,(z-158.9)/6.2))
    ear=min(1,max(0,(abs(x)-7.32)/.91))*u
    if ear>0:
        ridge=-.63+1.97*u
        depth+=(ridge-depth)*ear*(.24+.42*u**3)
        x+=side*ear*(.32*u**4-.13)
        z+=ear*(.26*u+.35*u**5+.23*(depth-ridge))
    if elf and abs(x)>7.6:
        f=min(1,(abs(x)-7.6)/2.5)
        return V((x+side*f*3,depth+f*1.6,z+f*.65))
    if li or fox:return V((x,depth,z))
    return V(feyrin_ear(x,depth,z))

def feyrin_ear(x,y,z):
    """Feyrin profile in cm. A high tip, convex rim and slim attached lobe."""
    outward=abs(x)
    if outward<=7.34 or z<=158.7 or z>166.2:return x,y,z
    side=1 if x>0 else -1
    u=min(1,(z-158.7)/7.15)
    t=min(1,(outward-7.34)/.87)
    weight=t*t*(3-2*t)
    # Open the bowl in the middle and carry the rear edge up to the apex.
    bowl=sin(pi*u)**1.35
    y+=weight*(bowl*(.57+.69*(y+.04))+.94*u**3)
    x+=side*weight*(.77*bowl+.14*u**3)
    z+=weight*(.52*u+.30*u**3)
    # Shorten the upper rim around the ear attachment. Keep the lobe and
    # inner ear fixed and compress the outer arc without cutting a flat edge.
    f=min(1,max(0,(z-159.25)/3.65))
    f=weight*f*f*(3-2*f)
    x-=side*f*.48*max(0,abs(x)-8.32)
    y-=f*.30*max(0,y+1.34)
    z-=f*.292*max(0,z-160.76)
    return x,y,z
facecol=material('Freckled complexion','FFFFFF',0,.56)
uvs=[];indices={}
for polygon in groups['body']:
    if min(vs[i,2] for i,t in polygon)<147:continue
    poly=[]
    for i,t in polygon:
        if i not in indices:
            p=transform(vs[i]);x,y,z=p
            bone='head'
            if z<153 and not (male and y<-5):bone=lambda pt:blend('chest','head',(pt[2]-146)/7)
            # Weighted lid deformation, leaving the globe and brow independent.
            f=bell((abs(x)-3.06)/1.5,1.08)*bell(z-162.8,.65)
            if 162.26<z<164.6 and y<-8.65 and f>.005:
                bone=lambda pt:blend('head','blink'+str(1 if x>0 else -1),min(1,f*1.45))
            indices[i]=vertex(p)
        poly.append(indices[i]);uvs.append(tex[t])
    face(poly,facecol)
skin_faces=len(faces)
# Clip unused UV regions before packing the head texture.
img=bpy.data.images.load(str(next(D.rglob('*_freckles.png'))))
w,h=img.size
pix=np.empty(w*h*4,dtype=np.float32);img.pixels.foreach_get(pix);pix=pix.reshape(h,w,4)
keep=np.zeros((h,w),bool);i=0
for poly in faces:
    arr=np.array(uvs[i:i+len(poly)])*[w,h];i+=len(poly)
    x,y=arr.min(0).astype(int);a,b=arr.max(0).astype(int)
    keep[max(0,y-9):b+10,max(0,x-9):a+10]=True
# Tint the lips and cheekbones in surface space, using the face UVs.
tint=np.zeros((h,w),np.float32)
shadow=np.zeros_like(tint)
i=0
for poly in faces:
    xy=np.array(uvs[i:i+len(poly)])*[w,h];i+=len(poly)
    x,y,z=np.mean([verts[p] for p in poly],axis=0)*100
    if y>-8:continue
    # A warm wash above the lash roots, deepest at the outer crease.
    dx=abs(x)-3.14
    lid_height=162.82-.21*dx**2
    shade=(.21+.12*dx)*bell(dx-.15,1.59)*bell(z-lid_height-.35,.55)
    if shade>.004 and z>162.23:
        a,b=xy.min(0).astype(int);c,d=xy.max(0).astype(int)
        area=shadow[max(0,b-2):d+3,max(0,a-2):c+3]
        np.maximum(area,shade,out=area)
    v=.275*bell(z-156.02,.49)*exp(-(abs(x)/2.19)**4)+.104*bell(abs(x)-4.67,1.9)*bell(z-160.31,1.22)
    if v<.008:continue
    a,b=xy.min(0).astype(int);c,d=xy.max(0).astype(int)
    zone=tint[max(0,b-2):d+3,max(0,a-2):c+3];np.maximum(zone,v,out=zone)
for j in range(4):tint=.2*(tint+np.roll(tint,2,0)+np.roll(tint,-2,0)+np.roll(tint,2,1)+np.roll(tint,-2,1))
pix[:,:,1]*=1-tint;pix[:,:,2]*=1-.74*tint
for j in range(6):
    shadow=.2*(shadow+np.roll(shadow,2,0)+np.roll(shadow,-2,0)+np.roll(shadow,2,1)+np.roll(shadow,-2,1))
for channel,tone in enumerate((.21,.086,.039)):
    pix[:,:,channel]+=(tone-pix[:,:,channel])*shadow
pix[~keep]=[.61,.36,.28,1.]
if li:
    luma=pix[:,:,0].copy()
    pix[:,:,0]=luma*.46-.19*tint
    pix[:,:,1]=luma*.405-.36*tint
    pix[:,:,2]=luma*.83+.27*tint
img.pixels.foreach_set(pix.ravel());img.update();img.pack()
del pix,tint,shadow,keep,zone,area
nodes=mats[facecol].node_tree;shader=nodes.nodes.get('Principled BSDF')
texnode=nodes.nodes.new('ShaderNodeTexImage');texnode.image=img
nodes.links.new(texnode.outputs[0],shader.inputs['Base Color'])
shader.inputs['Subsurface Weight'].default_value=.084
shader.inputs['Subsurface Scale'].default_value=.0026
shader.inputs['Specular IOR Level'].default_value=.28
sclera=material('Moonstone','FBFDFF' if li else 'F4E7D7',0,.29,.58 if li else 0)
liner=material('Liner','211933' if li else '713A2A',0,.71)
rays=[material('Iris fleck',h,0,.27) for h in ['99562D','D89D37','FCBE54','D58415','EBA738']]
if pixie:
    sclera=material('Obsidian','21151B',0,.17)
    rays=[material('Velvet iris',h,0,.19) for h in ['160E15','1D1319','2E1B20','211218','120D12']]
    liner=ink=material('Espresso','1B0F13',0,.36)
for s in [-1,1]:
    pos=transform((eye[0]*s,0,162))
    blink='blink'+str(s);gaze='gaze'+str(s)
    bones[blink]=('head',pos,pos+V((0,0,1)))
    bones[gaze]=('head',pos,pos+V((0,0,1)))
    bone=gaze
    oval(pos,(1.6,1.61,1.59),sclera,40)
    def cornea(x,z,depth=0):
        return pos+V((x-.047*s,-sqrt(1.623**2-(x-.047*s)**2-z*z)-depth,z+.018))
    if not li:
        grid([[cornea(r*cos(a),r*sin(a),.02) for a in angles(80)] for r in [.65,.575,.51,.34,.273,.001]],
              lambda i,j:ink if i in (0,4) else rays[random.randrange(5)])
        for x,z,r in [(-.24,.17,.10),(-.12,.23,.049),(.34,-.2,.029)]:
            oval(cornea(x,z,.052),(r,.033,r),glint,8)
    bone=blink
    lid=[(1.52,-1.46,161.87),(2.06,-1.66,162.19),(2.59,-1.68,162.36),(3.19,-1.63,162.38),(3.79,-1.49,162.26),(4.24,-1.11,162.01),(4.54,-.95,162.1)]
    lash=[transform((s*x,y-.071,z)) for x,y,z in lid]
    # Follow the blinking lid, with a fine upward flick at the outer corner.
    stroke=[p+V((0,.014,h)) for p,h in zip(lash,[0,.02,.04,.05,.07,.08,.12])]
    stroke.append(transform((s*4.78,-.87,162.39)))
    line(stroke,[.009,.038,.067,.087,.102,.09,.05,.003],liner,8,5)
    line(lash,[.009,.018,.031,.043,.052,.039,.003],ink,6,5)
    # Staggered fine lashes grow from the upper lid. Keep the tear duct clear,
    # fan the outer third and taper both ends of the row.
    lid_samples=smooth(lash,7)[6:-1]
    for j,(a,b) in enumerate(zip(lid_samples,lid_samples[1:])):
        variation=random.uniform(-.085,.065)
        for k in range(1 if male else 3):
            f=.06+.32*k+.052*sin(4.7*j+s)
            v=V(a).lerp(V(b),f)
            t=(j+f)/35
            length=(.29+.48*sin(pi*t**1.38)**.74+variation)*(1-.18*k)
            fan=.08+.71*t+.045*sin(2.7*j+2*k)
            reach=V((s*fan,-.68,.95-.28*t)).normalized()*length*(.53 if male else 1)
            arc=V((0,-.098,-.072))*length
            line([v,v+.28*reach+arc,v+.68*reach+arc,v+reach],
                 [.015,.013,.008,.0015],ink,5,2)
    bone='head'
# Place fine brow hairs directly on the skin.
from mathutils.bvhtree import BVHTree
bvh=BVHTree.FromPolygons([V(p)*100 for p in verts],faces[:skin_faces])
def surface(x,z,offset=.035):
    p=bvh.ray_cast(V((x,-30,z)),V((0,1,0)))[0]
    return V((x,p.y-offset if p else -8,z))
copper=palette.split()
brow=material('Brow',copper[0]);tones_brow=material('Brow tip',copper[3])
for s in [-1,1]:
    bone='head'
    for j in range(165):
        u=j/165;x=1.14+3.91*u
        # Relaxed portrait brow: straight rising body and a late tapered arch.
        def arch(v):return 164.54+.66*v-5.1*max(0,v-.64)**2
        w=(1.08 if male else .68)*(1-u**2.2)
        strand=random.uniform(-.48,.43)
        run=.09+.35*(1-exp(-8*u))
        pts=[surface(s*(x+t*run),arch(u+t*run/3.91)+w*(strand+.52*(t-.5)*exp(-6*u))+.035*sin(t*pi),.028+random.random()*.02) for t in (0,.48,1)]
        line(pts,[.025,.038*(1-.62*u),.005],brow if j%4 else tones_brow,4,2)
def lock(path,widths,count=9,base=1):
    line(path,widths,tones[base],12,5)
    pp=[V(p) for p in smooth(path,4)]
    ww=[r[0] for r in smooth([[w] for w in widths],4)]
    normal=V((0,-1,0));axes=[]
    for i,p in enumerate(pp):
        t=(pp[min(len(pp)-1,i+1)]-pp[max(i-1,0)]).normalized()
        normal=(normal-t*normal.dot(t)).normalized()
        axes.append((normal,t.cross(normal)))
    for j in range(count):
        phase=random.uniform(0,tau)
        curve=[]
        for i,(p,r,(u,v)) in enumerate(zip(pp,ww,axes)):
            a=phase+.19*sin(i*.27+phase)
            curve.append(p+max(.012,r)*(u*cos(a)+v*sin(a))*(1.015+.05*(j%3)))
        rad=random.uniform(.009,.025)
        line(curve,[rad*min(1,.08+i/3,.05+(len(pp)-1-i)/4) for i in range(len(pp))],random.choice(tones),4,1)
# Two swept patches share the part and nape. Fine, tapered ribbons follow
# the flow across each patch without the gaps between separate hair tubes.
bone='head'
tones=[material('Copper fiber',c,0,.48) for c in copper]
# Longitudinal fiber texture at three scales, mapped in each lock's own frame.
rng=np.random.default_rng(58)
y,x=np.mgrid[0:512,0:2048]
def grain(n,drift):
    a=rng.normal(size=n)
    u=(x*n/2048+drift*np.sin(y*.013+x*.017)+.24*np.sin(y*.024-x*.041))%n
    k=u.astype(int)
    return a[k]+(u-k)*(a[(k+1)%n]-a[k])
intensity=np.clip((.858+.044*grain(37,.09)+.071*grain(253,.38)+.102*grain(1259,1.3))
                  *(.85+.15*np.sin(pi*y/512)**.45),.42,1.)
fibers=bpy.data.images.new('Copper silk',width=2048,height=512,alpha=False)
fibers.pixels.foreach_set(np.stack([intensity,intensity**1.08,intensity**1.16,np.ones_like(x)],-1).astype('f').ravel())
fibers.pack()
for idx in tones:
    tree=mats[idx].node_tree
    bs=tree.nodes.get('Principled BSDF')
    texnode=tree.nodes.new('ShaderNodeTexImage');texnode.image=fibers
    mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    mix.inputs[2].default_value=mats[idx].diffuse_color
    tree.links.new(texnode.outputs[0],mix.inputs[1])
    tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
    bump=tree.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.00016
    bump.inputs['Strength'].default_value=.29
    tree.links.new(texnode.outputs[0],bump.inputs['Height'])
    tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    if 'Anisotropic' in bs.inputs:bs.inputs['Anisotropic'].default_value=.42
oval((0,1.6,166.5),(7.76,9.11,7.99),tones[1],48)
def fleece(points,thickness,col):
    rows=[]
    for i,p in enumerate(points):
        t=i/(len(points)-1)
        tangent=points[min(i+1,len(points)-1)]-points[max(0,i-1)]
        out=V((p.x,p.y-.33,max(0,p.z-163)))
        side=out.cross(tangent).normalized()
        depth=tangent.cross(side).normalized()
        w=thickness*(.04+sin(pi*t)**.47)
        rows.append([p-side*w,p+depth*w*.12,p+side*w])
    grid(rows,col,False)
chains={'fall':[(0,8,162),(0,11,148),(0,14,133),(0,15,111)],
        'curlL':[(8,-2,160),(9,-10,145),(9,-17,119)],
        'curlR':[(-8,-2,160),(-9,-10,145),(-9,-17,119)]}
if not li:chains.pop('curlL');chains.pop('curlR')
for side in ('L','R'):
    chains['veil'+side]=chains['fall']
if male:chains.clear()
for name,knots in chains.items():
    for i in range(len(knots)-1):
        bones[name+str(i)]=('head' if not i else name+str(i-1),knots[i],knots[i+1])
def hair_bind(name):
    def weight(p):
        if name=='fall' and abs(p[0])>.75:
            outer=hair_bind('veilL' if p[0]>0 else 'veilR')(p)
            f=min(1,(abs(p[0])-.75)/7)
            f=f*f*(3-2*f)
            result={}
            for key,w in outer.items():
                core=key.replace('veilL','fall').replace('veilR','fall')
                result[core]=w*(1-f)
                result[key]=result.get(key,0)+w*f
            return result
        z=p[2];knots=chains[name];prev='head'
        for i,(_,_,h) in enumerate(knots[:-1]):
            key=name+str(i)
            band=min(5.5,(h-knots[i+1][2])*.48)
            if z>=h-band:
                f=max(0,min(1,(h+band-z)/(2*band)))
                return blend(prev,key,f*f*(3-2*f))
            prev=key
        return {prev:1}
    return weight

def flow(side,q):
    # Roots follow the curvature of the forehead. Offsets fade at the crown.
    s=side; a=q*pi*.865
    parted=.051*sin(54*q)+.041*sin(104*q)+.09*sin(q*7)
    lift=.17*sin(14*q)+.26*s
    yc=.54-12.32*cos(a+.45)
    zc=163.09+11.88*sin(a+.45)
    return [V(r) for r in smooth([
        (parted+s*.044,yc,zc),
        (parted+s*.54,yc-.21*cos(a),zc+.52+.13*s),
        (s*2.46,.18-12.59*cos(a*.93+.46),163.51+12.04*sin(a*.93+.46)+lift),
        (s*4.73,-10.94*cos(a*.85+.477),163.52+10.66*sin(a*.85+.477)+.36*s),
        (s*6.88,-7.94*cos(a*.78+.395),163.23+8.68*sin(a*.78+.395)),
        (s*(7.94-1.31*q*q),-5.44*cos(a*.66+.18)+1.14*q,162.83+7.5*sin(a*.66+.18)),
        # One continuous guide from the part to the knot. Higher roots
        # take the shorter, higher path instead of doubling under the roll.
        (s*(8.43-3.59*q*q),-.28+7.64*q,163.93+6.68*sin(1.72*q)),
        (s*(9.09-5.94*q*q),4.81+5.27*q,161.52+7.46*sin(1.54*q)),
        (s*(8.88-6.96*q*q),8.03+3.72*q,160.04+7.56*sin(1.48*q)),
        (s*(6.65-5.41*q),11.31+1.65*q,159.34+6.88*q),
        (s*(3.32-2.47*q),13.44+.29*q,159.96+5.47*q),
        (s*(.34-.27*q),14.49-.36*q,162.56+1.41*q)],5)]
roots=[]
roll_edges={}
for s in [-1,1]:
    bone='head'
    rows=[]
    for j in range(93):
        q=j/92
        spine=flow(s,q);row=[]
        for i,p in enumerate(spine):
            t=i/(len(spine)-1)
            outward=V((p.x,p.y-1,p.z-163)).normalized()
            wave=.12*sin(17*q+4*t)+.042*sin(37*q-5*t)
            p+=outward*wave*sin(pi*t)**.64
            x=abs(p.x)
            if x<6.7 and p.y<0 and p.z>165:
                # Soften the edge over the first 2cm instead of a vertical cut.
                root_z=168.79-.056*x*x-.123*bell(x,.52)+.067*sin(x*1.74+s)*min(x,1)+.028*sin(x*2.94)
                fac=exp(-q*34)*min(1,(6.7-x)/1.1)
                p.z+=(root_z-p.z)*fac
                hit=bvh.ray_cast(V((p.x,-30,p.z)),V((0,1,0)))[0]
                if hit:
                    p.y=min(p.y,hit.y-.3)
                    p.y+=(hit.y-.031-p.y)*fac
            row.append(p)
        rows.append(row)
    roots.append([r[0] for r in rows])
    roll_edges[s]=rows
    grid(rows,tones[3],False,flip=s<0,across=True)
    grid([rows[0][:27],[p+V((0,1.1,.14)) for p in rows[0][:27]]],tones[1],False)
    # Trace the actual swept patch. Both ends disappear into the surface,
    # so no short free tips stand away from the forehead in profile.
    def hairline_point(u,v):
        i=int(u);j=int(v)
        a=rows[j][i].lerp(rows[j][i+1],u-i)
        b=rows[j+1][i].lerp(rows[j+1][i+1],u-i)
        return a.lerp(b,v-j)
    for j in range(143):
        u=random.uniform(.16,18.7)
        reach=random.uniform(2.7,4.9)
        rise=random.randint(2,7)*.22
        pts=[]
        for l in range(17):
            t=l/16
            p=hairline_point(u+reach*t,rise*t*t)
            # Feather the boundary by less than a millimetre. Keep the
            # exposed section tangent to the skin and always sweep outward.
            p.z-=(.024+.044*(.5+.5*sin(j*2.4)))*(1-t)**3
            hit=bvh.ray_cast(V((p.x,-30,p.z)),V((0,1,0)))[0]
            if hit:
                f=min(1,t*3)
                p.y+=(hit.y-p.y)*(1-f*f*(3-2*f))
            p.y+=.025*(1-t)**6+.05*t**6-.019*sin(pi*t)
            pts.append(p)
        fleece(pts,random.uniform(.005,.011),tones[random.randrange(1,6)])
    strands=138 if pixie else 333
    for j in range(strands):
        q=(j+random.random())/strands
        start=int(q*92);f=q*92-start
        rand=random.uniform(-.026,.077)
        sweep=[]
        for i,(p,r) in enumerate(zip(rows[start],rows[start+1])):
            t=i/(len(rows[0])-1)
            v=p.lerp(r,f);outward=V((v.x,v.y-1,v.z-163)).normalized()
            off=rand+.043*sin(t*12+q*37)+(.12 if j%23==0 else .014)*sin(pi*t)
            off*=min(1,t*9)**2*(.28+.72*min(1,q*9))
            sweep.append(v+outward*off)
        fleece(sweep,random.uniform(.009,.031),tones[random.choice([0,1,2,2,3,3,4,4,5,6,7,8])])
def rear(p):return V((0,1,0))
def fine_braid(points,radii,turns):
    # Three alternating strands remain legible as the braid tapers.
    spine=smooth([(*p,r) for p,r in zip(points,radii)],max(12,ceil(16*turns/(len(points)-1))))
    for j in range(3):
        path=[];width=[]
        for i,row in enumerate(spine):
            u=i/(len(spine)-1);p=V(row[:3]);r=row[3]
            d=V(spine[min(i+1,len(spine)-1)][:3])-V(spine[max(0,i-1)][:3])
            axis=d.cross(rear(p)).normalized()
            phase=turns*tau*u+tau*j/3
            path.append(p+r*(axis*sin(phase)+V((0,.56*sin(2*phase),0))))
            width.append(r*.65)
        line(path,width,tones[[2,4,3][j]],7,1)
        fleece([p+V((0,w*.98,0)) for p,w in zip(path,width)],.026,tones[5])
# A shallow temporal layer fills the gap between the hanging curl, the
# swept crown and the nape. The thin edge tucks under the protruding helix.
bone='head'
for s in (-1,1):
    rng_side=random.Random(318+s)
    def temple(u):
        path=[(6.08+.24*u,-6.8,160.18+5.77*u),
              (6.67+.43*u,-5.49,160.23+5.73*u),
              (7.09+.59*u,-4.43,160.82+5.19*u),
              (7.32+.65*u,-3.16,161.45+4.53*u),
              (7.41+.67*u,-1.93,161.86+3.85*u),
              (7.38+.61*u,-.37,161.52+3.69*u),
              (7.39+.59*u,1.13,160.12+4.53*u),
              (7.62+.64*u,2.17,158.21+5.81*u),
              (7.53+.83*u,3.62,156.37+6.94*u),
              (7.36+.76*u,5.55,154.38+7.87*u)]
        return [V((s*(x+.046*sin(13*u+.59*y)),y,z)) for x,y,z in smooth(path,4)]
    patch=[temple(j/32) for j in range(33)]
    grid(patch,tones[2],False,flip=s<0,across=True)
    for j in range(123):
        u=(j+rng_side.random())/123
        lift=rng_side.uniform(.025,.146)
        phase=rng_side.random()*tau
        pts=[]
        for i,p in enumerate(temple(u)):
            t=i/36
            p.x+=s*(lift+.027*sin(phase+11*t))*sin(pi*t)
            p.z+=.076*sin(phase+6*t)+(.32 if j%9==0 else .055)*(t-1)**3
            pts.append(p)
        fleece(pts,rng_side.uniform(.009,.029),tones[rng_side.choice([1,2,2,3,3,4,5,7])])
# Apply a shared silhouette correction to skull, crown, pins and braids.
# Preserve the facial plane and the helix in front of the mastoid.
def compact_crown(p):
    x,y,z=p
    def fade(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    depth=fade((y-.023)/.081)*fade((z-1.468)/.14)
    return (x,y-.016*depth,z-.008*fade((z-1.645)/.11))
verts=[compact_crown(p) if p[2]>1.46 else p for p in verts]
# Woodland brigandine. All ornament follows the same curved surface as the shell.
knit=material('Woven cloth',cloth,0,.38 if li else .76)
stitch=material('Moss binding','384842',0,.7)
hide=material('Waxed chestnut','211B21' if elf else '492B20',0,.49)
pants=material('Smoked walnut','D8D4CC' if fox else '44312D',0,.56)
rib=material('Oiled leather','513632',0,.46)
edge=material('Cut edge','281A1C',0,.66)
plate=material('Orange cuir bouilli','F5F0DF',0,.46)
burnish=material('Saddle edge','94320E',0,.46)
carve=material('Stamped relief','68270F',0,.59)
brass=material('Old brass','D9A05B',.66,.37)
thread=material('Waxed flax','C5935B',0,.65)
# Seamless fabric samples in physical units. Each material has its own
# micro-relief map and dye variation, shared by Cycles, glTF and WebGL.
boot=material('Espresso full grain','402518',0,.52)
cuff=material('Burnished boot cuff','51301D',0,.47)
sole=material('Stacked heel','201511',0,.75)
welt=material('Polished welt','603C26',0,.46)
cord=material('Waxed boot lace','92613C',0,.66)
boot_thread=material('Saddle stitch','BA8A5D',0,.68)
def textile(name,knitted=False,boot_hide=False):
    n=512
    v,u=np.mgrid[0:n,0:n]/n
    rand=np.random.default_rng(783)
    def noise(w):
        field=rand.standard_normal((w,w))
        i,j=(u*w).astype(int),(v*w).astype(int)
        a,b=u*w-i,v*w-j
        return ((1-a)*field[i,j]+a*field[(i+1)%w,j])*(1-b)+b*((1-a)*field[i,(j+1)%w]+a*field[(i+1)%w,(j+1)%w])
    grit=noise(512)
    if knitted:
        # Alternating limbs of a stockinette stitch, twisted ply and fuzz.
        col=u*44+.032*noise(16)
        course=v*51+.035*noise(16)
        tilt=np.abs(col%1-.5)
        loop=course-1.08*tilt
        ply=np.sin(tau*(3*loop+col))
        h=.22*np.cos(tau*col)+.37*np.cos(tau*loop)+.073*ply+.055*grit
        tone=.895+.122*h+.041*noise(92)+.027*grit
    else:
        pore=noise(155)
        h=.19*noise(36)+.115*pore+.078*grit-.24*np.maximum(0,pore-1)
        tone=.918+.051*noise(7)+.031*noise(38)+.126*h
    if boot_hide:
        # Irregular pores and fine branching breaks in the grain, tileable in UV.
        cell=noise(69)+.36*noise(146)
        fissure=np.exp(-11*cell**2)
        h=.18*cell-.27*fissure+.115*grit+.08*noise(225)
        tone=.91+.053*noise(6)+.045*noise(23)+.17*h-.057*fissure
    nx=(np.roll(h,1,1)-np.roll(h,-1,1))*.69
    ny=(np.roll(h,1,0)-np.roll(h,-1,0))*.69
    normal=np.stack([nx,ny,np.ones_like(nx)],axis=-1)
    normal=.5+.5*normal/np.linalg.norm(normal,axis=-1,keepdims=True)
    def sample(suffix,values):
        im=bpy.data.images.new(name+suffix,width=n,height=n,alpha=False)
        if suffix==' grain':im.colorspace_settings.name='Non-Color'
        rgba=np.concatenate([values,np.ones((n,n,1))],axis=-1)
        im.pixels.foreach_set(np.clip(rgba,0,1).astype('f').ravel())
        im.pack()
        return im
    return sample(' dye',np.repeat(tone[:,:,None],3,axis=2)),sample(' grain',normal)
wool_maps=textile('Forest wool',True)
leather_maps=textile('Chestnut leather')
boot_maps=textile('Oiled hide',boot_hide=True)
cloth_colors={}

for mat in [knit,pants,plate,hide,rib,burnish,boot,cuff]:
    cloth_colors[mats[mat].name]=list(mats[mat].diffuse_color)
    tree=mats[mat].node_tree
    bs=tree.nodes.get('Principled BSDF')
    maps=wool_maps if mat==knit else boot_maps if mat in (boot,cuff) else leather_maps
    albedo=tree.nodes.new('ShaderNodeTexImage');albedo.image=maps[0]
    grain=tree.nodes.new('ShaderNodeTexImage');grain.image=maps[1]
    mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1;mix.inputs[2].default_value=mats[mat].diffuse_color
    tree.links.new(albedo.outputs[0],mix.inputs[1]);tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
    bump=tree.nodes.new('ShaderNodeNormalMap')
    bump.inputs['Strength'].default_value=.78 if mat==knit else .62
    tree.links.new(grain.outputs[0],bump.inputs['Color'])
    tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    if mat==knit:bs.inputs['Sheen Weight'].default_value=.24
bone=body

loft([(97,0,0,16.8,11.85),(103,0,0,14.4,10.55),(110,0,0,12.6,9.45),(116,0,0,11.9,8.78),(126,0,-.3,14.4,10.3),(133,0,-.8,15,10.55),(138,0,0,16.9,9.1),(141,0,0,17.4,8.32),(144,0,0,12,6.76),(146,0,0,6,5.96),(149,0,0,5.38,5.75),(151,0,0,5.31,5.57)],knit,52,4)
joint_maps={}
for s in [-1,1]:
    # Both hands at rest, thumbs angled toward the front of the thighs.
    shoulder=V((s*16.52,0,138.55-.35*s))
    elbow=V((s*(24 if li or elf else 21.73),1.4+s,109.5-.46*s))
    wrist=V((s*((27 if li or elf else 24.18)+.68*s),-5.37+2.24*s,84.65-.43*s))
    if pixie:
        elbow.x=s*26.3
        wrist.x=s*31.6
        fwd_lean=.35
    if fox:
        elbow.x=s*23.4
        wrist.x=s*24.8
    fwd=V((-.115*s,-.19,-1)).normalized()
    if pixie:fwd=V((fwd_lean*s,-.20,-1)).normalized()
    across=V((-.38*s,-1,.11)).normalized()
    palm=wrist+fwd*6
    arm,fore,hand=[k+str(s) for k in ('arm','forearm','hand')]
    bones[arm]=('chest',shoulder,elbow);bones[fore]=(arm,elbow,wrist);bones[hand]=(fore,wrist,palm)
    bone=arm
    axis=(elbow-shoulder).normalized()
    line([shoulder+axis*t for t in (-5.23,-4.8,-2,1,6,13,20,25,28,30)],[1.25,2.84,5.2,5.83,5.57,5.02,4.38,3.93,4.02,3.54],knit,32,3)
    bone=fore
    def along(t):return elbow.lerp(wrist,t)
    line([along(-.13),elbow,along(.21),along(.34),along(.56),along(.77),wrist],[2.22,4.08,4.55,4.47,3.96,3.26,2.98],knit,28,3)
    bone=hand
    # Retarget anatomical palms and fingers into the sleeve openings.
    prefix='joint-'+('l' if s>0 else 'r')+'-'
    def landmark(name):return V(group(prefix+name).mean(0))
    origin=landmark('hand')
    def basis(forward,thumb):
        u=forward.normalized()
        v=(thumb-u*thumb.dot(u)).normalized()
        return Matrix((u,v,u.cross(v))).transposed()
    source=basis(landmark('finger-3-1')-origin,landmark('finger-2-1')-landmark('finger-5-1'))
    target=basis(fwd,across)
    joint_maps[s]={}
    if li or elf:
        for k in range(2,6):
            for l in (1,2):
                u,v,w=source.transposed()@(landmark('finger-%d-%d'%(k,l))-origin)
                joint_maps[s][k,l]=wrist+target@V((u*1.02,v*.97*(1-.025*max(u-6,0)),.97*(w+.038*max(u-7,0)**2*s)))
    remap={}
    foreaxis=(wrist-elbow).normalized()
    def position(i):
        if i not in remap:
            local=source.transposed()@(V(vs[i])-origin)
            u,v,w=local
            scale=.97 if u>1 else .95
            # Keep a small overlap under the cuff, with a gentle taper at the wrist.
            depth=scale*(w+.038*max(u-7,0)**2*s)
            p=wrist+target@V((max(0,u)*1.02,v*scale*(1-.025*max(u-6,0)),depth))+foreaxis*min(0,u)
            if male:p=wrist+(p-wrist)*.8
            if pixie and u<0:
                p=wrist+foreaxis*u+(p-wrist-foreaxis*u)*max(.27,1+.17*u)
            remap[i]=vertex(p)
        return remap[i]
    for poly in groups['body']:
        ids=[i for i,t in poly]
        if all(s*vs[i,0]>37 and vs[i,2]<114.5 for i in ids):
            face([position(i) for i in ids],skin)
for s in (-1,1):
    thigh,shin,foot=[part+str(s) for part in ('thigh','shin','foot')]
    bones[thigh]=('root',(8*s,0,90),(10*s,-1,47))
    bones[shin]=(thigh,(10*s,-1,47),(10*s,0,9))
    bones[foot]=(shin,(10*s,0,9),(10*s,-15,4))
# Keep material boundaries independent but fuse all anatomical sections of
# each garment. Relax the union, then bind vertices across the joint zones.
def shape_trousers(x,y,z):
    """Tailor the back panel in centimetres. Fade below the belt and at the harness."""
    if y<=0 or z<79 or z>102.1:return x,y,z
    def ease(t):
        t=min(1.,max(0.,t))
        return t*t*(3.-2.*t)
    # Blend the lumbar slope across the full distance to the belt. Keep
    # the side seams and front panel fixed as the rear contour rounds out.
    rear=ease(y/8)
    gate=ease((z-79)/5)*ease((102.1-z)/7.6)*rear
    lumbar=.26*bell(z-99.7,2.12)*ease((102.1-z)/2.4)*rear
    a=abs(x)
    volume=2.28*bell(a-7.5,7.85)*bell(z-90.9,6.85)
    # Carry the upper curve toward the belt and round the lower transition.
    volume+=bell(a-5.2,9.2)*(1.35*bell(z-96.8,4.5)+.62*bell(z-89.4,4.4))
    seam=(.69*bell(a,1.75)+.19*bell(a,.47))*bell(z-90.2,7.95)
    fold=z-(84.32+.030*(a-6.8)**2)
    # Keep a soft fold medially and let it disappear toward the outer thigh.
    hem=bell(a-5.9,4.2)*(.22*bell(fold,1.28)-.11*bell(fold-1.65,1.56))
    tension=.07*bell(z-83.64+.25*(a-10.6),1.1)*bell(a-12.8,3.28)
    width=ease((z-79)/5)*ease((101-z)/4)*rear
    return x*(1+.008*width*bell(z-91,6)),y+lumbar+gate*(volume-seam-hem-tension),z

# Sculpt tension ridges paired with shallow compression troughs. Coordinates
# are in centimetres, so folds keep their width around a tapered limb.
def fold(t,w):
    return bell(t,w)-.65*bell(t-w*1.23,w*.7)
def dress(p,normal,mat):
    x,y,z=p; a=abs(x); side=1 if x>=0 else -1
    if mat==pants:
        p=V(shape_trousers(x,y,z))
        front=max(0,-normal.y)
        inner=bell(a-5.7,5)
        knee=bell(a-10,5.6)
        height=.0
        # Diagonal pulls radiate from the fly and die before the side seam.
        for level,slope,amount in [(86,.49,.34),(88,.33,.28),(94,-.21,.21),(98,-.34,.16)]:
            height+=front*inner*amount*fold(z-level-slope*a-.23*side,.75)
        for level,slope,amount in [(57,.23,.32),(59,-.14,.21),(61,.21,.14),(77,.32,.23)]:
            height+=amount*knee*fold(z-level-slope*(a-10)*side-.18*y,.72)
        height+=max(0,normal.y)*(.31*fold(z-47+.18*x,.77)+.19*fold(z-50-.22*a,.84))
        height+=front*bell(z-94,6)*(.14*bell(x-.62,.32)-.12*bell(x,.33))
    else:
        height=0
        sleeve=min(1,max(0,(a-14)/4))
        u=a-21.5
        # Accumulated cloth at the elbow crease and above the cuff.
        for level,dx,dy,amp,width in [(90,.28,-.26,.32,.66),(92,-.24,.21,.23,.74),
                (95,.35,.17,.14,.86),(104,.24,.36,.23,1.08),(107,-.5,.24,.38,.88),
                (109,.12,-.35,.46,.93),(111.7,.34,.14,.33,.89),(114,-.21,.4,.24,1.15),
                (127,.71,.41,.22,1.3),(131,-.51,.37,.24,1.18),(135,.55,-.17,.19,1.06)]:
            height+=sleeve*amp*fold(z-level-dx*u-dy*y-.43*side-.035*u*u,width)*(.74-.24*normal.y)
        height+=(1-sleeve)*(.09*fold(z-146.25+.095*x,.74)+.055*fold(z-149-.12*x,.69))
        height+=.22*bell(a-8,6)*fold(z-143.5+.19*a,.81)
        if fox:
            height+=sleeve*(.56*bell(z-103,14)+.27*bell(z-123,13))
            height+=(1-sleeve)*(.89*bell(z-117,11)+.23*bell(z-132,8))
            for level,slope in [(110,.18),(114,-.26),(118,.31)]:
                height+=(1-sleeve)*.27*fold(z-level-slope*x,.92)
    return p if mat==knit and (li or pixie) else p+normal*height

def weld_garment(material_id,spacing):
    indices=[i for i,m in enumerate(mids) if m==material_id]
    islands=[faces[i] for i in indices]
    lookup={v:i for i,v in enumerate(sorted({v for poly in islands for v in poly}))}
    geo=bpy.data.meshes.new('Garment pattern')
    geo.from_pydata([verts[v] for v in lookup],[],[[lookup[v] for v in f] for f in islands])
    geo.update()
    form=bpy.data.objects.new('Garment form',geo)
    sc.collection.objects.link(form)
    bpy.context.view_layer.objects.active=form
    form.select_set(True)
    geo.remesh_voxel_size=spacing*.01
    geo.use_remesh_preserve_volume=True
    bpy.ops.object.voxel_remesh()
    form.data.update()
    mod=form.modifiers.new('Blend garment joins','SMOOTH')
    mod.factor=.82;mod.iterations=7
    bpy.ops.object.modifier_apply(modifier=mod.name)
    mask=form.vertex_groups.new(name='Anatomical transitions')
    for v in form.data.vertices:
        x,y,z=v.co*100
        if material_id==pants:
            strength=min(1,bell(z-87,10)*1.26+.065)
        else:
            strength=min(1,.09+bell(z-140,5.7)*bell(abs(x)-16,7)+bell(z-111,5)*bell(abs(x)-26,6))
        mask.add([v.index],strength,'REPLACE')
    mod=form.modifiers.new('Relax hips, shoulders and elbows','SMOOTH')
    mod.vertex_group=mask.name;mod.factor=.84;mod.iterations=34 if material_id==pants else 18
    bpy.ops.object.modifier_apply(modifier=mod.name)
    # One continuous region per limb, transitioning gradually to trunk weights.
    def bind(p):
        x,y,z=p;sign='1' if x>=0 else '-1'
        if material_id==pants:
            if z<62:return blend('shin'+sign,'thigh'+sign,(z-41)/12)
            return blend('thigh'+sign,'root',max((z-78)/16,(1-abs(x)/5)*min(1,max(0,(z-75)/8))))
        if pixie and z<132:
            # The exposed arms separate from the bodice below the armpit.
            if abs(x)<15.5:return body(p)
            if z>117:return blend('chest','arm'+sign,min((abs(x)-15.5)/3,(135-z)/6))
        elif abs(x)<14 or (abs(x)<18 and z<124):return body(p)
        h=V(bones['arm'+sign][1]);e=V(bones['arm'+sign][2]);w=V(bones['forearm'+sign][2])
        axis=((e-h).normalized()+(w-e).normalized()).normalized()
        f=(V(p)-e).dot(axis)
        if f>-7:return blend('arm'+sign,'forearm'+sign,(f+7)/14)
        return blend('chest','arm'+sign,(abs(x)-14)/6+(140-z)*.045)
    if material_id==knit:
        # Fit the remeshed sleeve cap and trapezius to one continuous
        # silhouette. Fade the correction into the underarm and neck.
        outline=np.array(smooth([(5,148),(6.6,146.4),(8,145.32),(10,144.6),
            (13,143.78),(16,143.03),(18,142.14),(19.6,140.92),
            (20.8,139.36),(21.7,137.45),(22.4,134.6)],10)).T
        cloud=np.empty(len(form.data.vertices)*3,dtype='f')
        form.data.vertices.foreach_get('co',cloud)
        cloud=cloud.reshape(-1,3)*100
        bins=np.arange(5,22.51,.25)
        caps={}
        for sign in [-1,1]:
            part=cloud[(cloud[:,0]*sign>4)&(cloud[:,2]>130)]
            heights=[max(part[abs(part[:,0]*sign-x)<.25,2],default=130) for x in bins]
            diff=np.interp(bins,outline[0],outline[1])-heights
            # Carry the lowering out to the full sleeve width. Fading back
            # to the old cap at the lateral edge would create a raised lip.
            diff=np.clip(diff,-2.6,1.6)
            diff[bins>=19]=np.interp(bins[bins>=19],[19,20,21,22.5],
                                     [diff[bins==19][0],-1.98,-2.20,-2.24])
            kernel=np.hanning(13)
            caps[sign]=np.convolve(np.pad(diff,6,mode='edge'),kernel/kernel.sum(),'valid')
    start=len(verts)
    for v in form.data.vertices:
        rest=v.co*100
        tailored=dress(rest,v.normal,material_id)
        if material_id==knit and abs(rest.x)>6 and rest.z>124:
            x=abs(rest.x)
            t=min(1,(rest.z-124)/12,(x-6)/2)
            tailored.z+=t*t*(3-2*t)*np.interp(x,bins,caps[1 if rest.x>0 else -1])
        verts.append(tuple(tailored*.01))
        weights.append(bind(rest))
    for i in reversed(indices):
        del faces[i];del mids[i]
    for poly in form.data.polygons:face([start+i for i in poly.vertices],material_id)
    bpy.data.objects.remove(form,do_unlink=True)
    bpy.data.meshes.remove(geo)
weld_garment(knit,.37)
if not li:
    for idx in {i for f,m in zip(faces,mids) if m==knit for i in f}:
        x,y,z=V(verts[idx])*100
        if z<106 and abs(x)<18:
            shrink=1-.26*min(1,(106-z)/6)
            verts[idx]=(x*.01*shrink,y*.01*shrink,z*.01)
if li:
    for idx in {i for f,m in zip(faces,mids) if m==knit for i in f}:
        x,y,z=V(verts[idx])*100
        if abs(x)<17 and 112<z<140:
            g=min(1,(140-z)/5,(z-112)/6)*min(1,(17-abs(x))/2)
            x*=1-.098*g
            y*=1-.093*g
        if z<96:
            a,b=bones['forearm'+('1' if x>0 else '-1')][1:]
            v=a.lerp(b,min(1,(z-a.z)/(b.z-a.z)))
            g=min(1,(96-z)/10)
            x+=(v.x-x)*g*.44
            y+=(v.y-y)*g*.29
        verts[idx]=tuple(V((x,y,z))*.01)
    arm_surface=BVHTree.FromPolygons([V(p)*100 for p in verts],[f for f,m in zip(faces,mids) if m==knit])
    mids[:]=[skin if m==knit else m for m in mids]
def garment(profile,mat,slit=False):
    global bone
    # Long skirt pleats widen toward the hem. A soft knee blend keeps the front clear.
    def drape(p):
        x,y,z=p
        influence=min(.89,max(0,(92-z)/33))
        k=min(1,max(0,(x+8)/16))
        bend=min(1,max(0,(z-35)/25))
        influences={'root':1-influence,'thigh1':k*bend*influence,'thigh-1':(1-k)*bend*influence,
                'shin1':k*(1-bend)*influence,'shin-1':(1-k)*(1-bend)*influence}
        del influences[min(influences,key=influences.get)]
        return {k:v/sum(influences.values()) for k,v in influences.items()}
    bone=drape
    rows=[]
    for z,w,d in smooth(profile,8):
        t=(profile[-1][0]-z)/95
        gap=.245*min(1,max(0,(77-z)/57))**.78 if slit else 0
        row=[]
        for a in np.linspace(.54+gap,tau+.54-gap,176):
            ripple=(.13+t**1.4)*(sin(12*a+t*2)+.44*sin(21*a-t*3)+.31*sin(7*a+t))
            row.append(V(((w+ripple)*sin(a),-(d+ripple)*cos(a),z+t*t*(.59*sin(6*a)+.33*cos(11*a)))))
        rows.append(row)
    grid(rows,mat,False)
    for row in (rows[0],rows[-1]):line(row,.12,light,6,1)
    for j in (0,-1):line([r[j] for r in rows if r[j].z<77],.085,light,6,1) if slit else None
    bone='root'
def face_mark(points,widths,col):
    line([surface(x,z,.054) for x,z in points],widths,col,9,3,.25)
def ribbon(s,start,end,radii,turns):
    global bone
    axis=(end-start).normalized()
    u=V((0,-1,0));u=(u-axis*u.dot(axis)).normalized();v=axis.cross(u)
    for direction in (-1,1):
        rows=[]
        for t in np.linspace(.045,.945,126):
            a=t*tau*turns*direction+.4*s
            pt=start.lerp(end,t)
            radius=np.interp(t,np.linspace(0,1,len(radii)),radii)+.17+direction*.07
            normal=u*cos(a)+v*sin(a)
            edge=[]
            for k in (-.68,-.55,0,.55,.68):
                center=pt+axis*k
                hit=arm_surface.ray_cast(center,normal,7)[0]
                edge.append((hit or center+normal*radius)+normal*(.145+direction*.066+.04*cos(k*pi/1.4)))
            rows.append(edge)
        grid(rows,hide,False,flip=direction>0)
        for j in (0,-1):line([r[j] for r in rows],.048,welt,5,1)
def sandals(s):
    global bone
    x=s*10.3
    bone=lambda p:blend('foot'+str(s),'shin'+str(s),(p[2]-6)/7)
    loft([(3,x,1,3.42,4),(9,x,0,3.5,4.3),(17,x,0,4.13,4.9),(30,x,0,5.7,6.3),(43,x,0,5.2,6)],skin)
    bone='foot'+str(s)
    loft([(.1,x,-5,5,12),(.45,x,-5,5.26,12.35),(1.37,x,-5,5.2,12.29)],sole,56)
    ring(x,-5,1.38,5.16,12.28,.17,welt)
    oval((x,-3.5,3.4),(4.38,9.81,2.57),skin,36)
    oval((x,-1.6,5.65),(3.61,5.12,3.72),skin,28)
    oval((x,-12.3,2.56),(4.51,2.89,1.02),skin,28)
    for j in range(5):
        oval((x+s*(j*1.75-3.42),-14.24+.33*j,2.67),(1.04-.064*j,2.05-.12*j,1.19-.11*j),skin,18)
    for y,h,w in [(-12,2.7,4.82),(-7.8,4.4,4.55),(-4,6.5,4.24)]:
        grid([[(x+w*sin(a),y+k,1.5+h*cos(a)) for a in np.linspace(-1.57,1.57,36)] for k in (-.77,0,.77)],hide,False)
    for z in (8.7,11):ring(x,0,z,3.7,4.53,.43,hide)
if li:
    pearl=material('Pearlescent tattoos','F1F4FF',.1,.32,.13)
    fin=material('Violet fin','9175E7',.18,.28)
    bone='head'
    face_mark([(x,159.56+.37*x+.26*sin(.82*x)) for x in np.linspace(-5.6,5.75,40)],
              [.034+.73*sin(pi*j/39)**.8 for j in range(40)],pearl)
    for s in (-1,1):
        bone='head'
        for j in range(3):
            face_mark([(s*(5.13+j*.41+.21*sin(t*pi)),158.15+j*.35+1.57*t) for t in np.linspace(0,1,9)],
                      [.01,.06,.09,.113,.12,.11,.088,.04,.01],tones[1])
        lock([(s*4,9,165),(s*6,7,158),(s*7,3,154),(s*7,0,153)],[3.9,3.76,2.85,.7],24)
        bone=hair_bind('curlL' if s>0 else 'curlR')
        fine_braid([(s*x,y,z) for x,y,z in [(7,3,159),(8,0,154),(8,-6,149),(9,-10,143),(9,-15.6,134),(8,-16.3,127),(8,-15,120)]],[1.65,1.61,1.37,1.21,1.04,.93,.68],4.7)
        ring(s*8,-15,120,1,.91,.19,gold)
        lock([(s*8,-15,120),(s*8,-14.7,118),(s*8.5,-14,115)],[.65,.82,.035],18)
        h,e=bones['arm'+str(s)][1:];wrist=bones['forearm'+str(s)][2]
        bone=lambda p:blend('arm'+str(s),'forearm'+str(s),(116-p[2])/14)
        ribbon(s,h.lerp(e,.16),e,[5.77,5.34,4.96,4.54,4.13,3.98],1.52)
        ribbon(s,e,wrist,[4.04,4.59,4.37,3.82,3.21,3],1.7)
        bone='hand'+str(s)
        for k in (0,1):
            ring(wrist.x,wrist.y,wrist.z+1+k,2.05,2.47,.43,hide)
        for j in range(2,5):
            rows=[]
            for t in np.linspace(0,.68,9):
                pts=[]
                for k in (j,j+1):
                    p=joint_maps[s][k,1].lerp(joint_maps[s][k,2],t)
                    pts.append(p)
                rows.append([pts[0].lerp(pts[1],u)+V((0,0,.46*t*sin(pi*u))) for u in np.linspace(0,1,7)])
            grid(rows,fin,False)
        bone=body
        rows=[]
        for t in np.linspace(0,1,36):
            rows.append([V((s*(11.4+u*5.46*sin(pi*t)**.79+2.8*t),2.4+u*(2+sin(6*t)),119-21*t-1.74*u*sin(pi*t))) for u in np.linspace(0,1,16)])
        grid(rows,fin,False,flip=s<0)
        line([r[-1] for r in rows],.105,tones[4],7,1)
        for row in rows[3::5]:line(row,.06,pearl,6,1)
        sandals(s)
        bone=lambda p:blend('shin'+str(s),'thigh'+str(s),(p[2]-40)/14)
        loft([(38,s*10.3,0,5.34,6.13),(48,s*10,0,5.85,6.28),(66,s*9.5,0,7.42,8.42),(85,s*9,0,8.98,10.4),(96,s*8,0,8.33,9.29)],skin)
    bone=body
    def wrap(a,t):
        z=117+3*sin(a)+t*(18-3*sin(a))
        r=.13*sin(19*t+4*sin(a))
        pt=V(((13+3.05*t+r)*sin(a),-(9.86+1.88*t+3.28*bell(t-.72,.32)*max(0,cos(a))**2+r)*cos(a),z))
        if cos(a)<0:
            hit=arm_surface.ray_cast(V((0,0,z)),V((pt.x,pt.y,0)).normalized(),19)[0]
            if hit:
                pt=pt.lerp(hit+V((.23*sin(a),-.23*cos(a),0)),min(1,-cos(a)*2.1))
        return pt
    rows=[[wrap(a,t) for a in angles(112)] for t in np.linspace(0,1,50)]
    grid(rows,knit)
    for row in [rows[0],rows[-1]]:line(row+[row[0]],.095,light,6,1)
    grid([[(w*sin(a),-d*cos(a),z-3.1*sin(a)) for a in angles(100)] for z,w,d in [(99,16.45,11.97),(104,14.53,10.93),(109,13.45,10.09)]],pearl)
    for a in [-.45,-.15,.15,.45]:
        oval((12.55*sin(a),-9.44*cos(a),112.4-3.1*sin(a)),(.92,.34,.9),pearl)
    bone='chest'
    for a in np.linspace(-1.22,1.22,7):oval((5.6*sin(a),-5.83*cos(a),147.51),(.53,.52,.54),pearl)
    garment([(7,30,22),(22,27,20),(53,23,17),(82,20.8,14.89),(93,19.8,14),(101,16.67,12.65)],knit,True)

if male:
    bone='root'
    loft([(81.9,0,0,4.75,5.3),(87,0,.58,13.83,10.73),(92,0,1.03,18.71,12.76),(97,0,.88,18.48,12.47),(102,0,0,16.6,11.55),(109,0,0,14.26,10.9),(112,0,0,13,10.25)],pants,54,4)
    for s in (-1,1):
        def legs(p):
            if p[2]>83:return blend('thigh'+str(s),'root',(p[2]-83)/12)
            if p[2]>30:return blend('shin'+str(s),'thigh'+str(s),(p[2]-42)/10)
            return blend('foot'+str(s),'shin'+str(s),(p[2]-6)/7)
        bone=legs
        x=s*10.3
        leg=[(29,x,0,5.46,6.55),(38,x,0,5.76,6.53),(45,x,-.69,5.87,6.32),(49,x,-.62,5.96,6.88),(54,x,-.43,6.43,7.44),(59,s*10,.04,6.91,8.25),(67,s*9.64,0,7.94,9.52),(75,s*9.22,0,8.95,10.66),(83,s*8.91,.14,9.68,11.38),(89,s*8.77,.92,10.16,11.67),(94,s*8.4,1,9.78,10.42),(98,s*7.9,1,7.26,8.3)]
        if fox:
            leg=[(4,x,0,7.2,8.6),(7,x,0,8.47,9.15),(12,x,0,8.12,8.98),(20,x,0,8.3,9.22)]+[(z,c,y,max(w,8.08),max(d,9.15)) for z,c,y,w,d in leg]
        if theron:leg=[(z,c,y,min(w,abs(c)-1.3) if z<=75 else w,d) for z,c,y,w,d in leg]
        loft(leg,pants,44,4)
    weld_garment(pants,.45)
if fox:
    bone='root'
    loft([(100,0,0,17.51,12.22),(104,0,0,16.84,12.24),(108,0,0,15.58,11.49),(110,0,0,15.75,11.73),(113,0,0,14.06,10.64),(116,0,0,12.21,9.04)],knit,72,5,lambda a,z:2.83*sin(a)*max(0,(116-z)/16))
    fur=material('Russet fur','D96524',0,.66)
    honey=material('Guard hairs','EF8B3D')
    ivory=material('Cream fur','FFF1DA')
    bone='head'
    for s in (-1,1):
        # Each iteration ends on the trouser leg. Reset before placing the bob and ear.
        bone='head'
        # Broad overlapping panels make the blunt bob.
        for j in range(23):
            a=-.48+2.11*j/22
            def panel(r,z):
                return V((s*r*cos(a),2+r*sin(a)*1.12,z))
            h=150+.33*sin(j*8)+1.78*max(0,-sin(a))
            lock([panel(5,169),panel(8,165),panel(8.55,158),panel(8.98,h+1),panel(9,h)],
                 [1.5,1.33,1.27,1.09,.63],13,random.choice([2,3,4]))
        lock([(s*2,-9,170),(s*6,-8,166),(s*7.65,-6,158),(s*7.6,-5.4,150.8)],[.8,1.38,1.03,.76],23,4)
        if s==-1:
            # Build a single ear with the lower rim buried in the crown.
            start_v,start_f=len(verts),len(faces)
            loft([(166,5.1,0,2.75,2.19),(169,5.65,0,4.02,2.64),
                  (172,6.35,-.3,3.63,2.35),(176,7.61,-.2,2.27,1.48),
                  (181,9.53,.5,.11,.13)],fur,42,6)
            loft([(170,6,-1.81,2.55,.74),(173,6.69,-2.11,2.12,.69),
                  (178.9,9,-.7,.05,.04)],ivory,32)
            for j in range(53):
                t=j/53
                x=9.84-.54*t
                z=170+9*t
                line([(x-.8,0,z-1.37),(x,-.1,z),(x+random.uniform(.11,.76),-.3,z+random.uniform(.8,1.85))],[.5,.26,.01],honey if j%3 else fur,6)
            offset=len(verts)-start_v
            for x,y,z in verts[start_v:]:
                verts.append((-x,y,z))
                weights.append({'head':1})
            for i in range(start_f,len(faces)):
                face([v+offset for v in reversed(faces[i])],mids[i])
        bone='foot'+str(s)
        x=s*10.3
        loft([(.2,x,-5,5.4,12.84),(1.61,x,-5,5.71,13)],sole,48)
        loft([(1.44,x,-5,5.68,12.94),(3.29,x,-5,5.63,12.89),(5.25,x,-4.7,5.21,11.81),(7.34,x,-1.44,4.55,7.8)],linen,52)
        ring(x,-5,2,5.7,13,.158,welt)
        for a in angles(68):line([(x+5.51*sin(b),-5-12.55*cos(b),4.2) for b in (a,a+.06)],.067,hide,5,1)
        bone=lambda p:blend('shin'+str(s),'thigh'+str(s),(p[2]-41)/12)
        for j in (-.95,-.54,0,.54,.95):
            line([(s*(10.3+8.26*sin(j)+.23*sin(z*.23+j)),-9.14*cos(j)-.44*bell(z-48,6),z) for z in range(9,62)],.094,linen,5,1)
    bone=body
    shirt=BVHTree.FromPolygons([V(p)*100 for p in verts],[f for f,m in zip(faces,mids) if m==knit])
    def pocket(u,t,pad=0):
        x=-7+4*u
        z=122.6+10.1*t+1.16*abs(u)**4*(1-t)**5+.29*u*u*t
        hit=shirt.ray_cast(V((x,-30,z)),V((0,1,0)))[0]
        ease=.15+.46*(1-u*u)*t+.13*bell(t-.92,.061)
        return hit-V((0,ease+pad,0))
    grid([[pocket(u,t) for u in np.linspace(-1,1,29)] for t in np.linspace(0,1,33)],knit,False)
    for t in (.84,1):
        line([pocket(u,t,.04) for u in np.linspace(-1,1,32)],.096,welt,7,1)
    for s in (-1,1):
        line([pocket(s,t) for t in np.linspace(0,1,30)],.084,welt,7,1)
        for t in np.linspace(.055,.93,17):
            line([pocket(.938*s,h,.064) for h in (t,t+.029)],.036,thread,5,1)
        oval(pocket(.88*s,.918,.095),(.211,.12,.211),brass)
    for u in np.linspace(-.92,.87,15):
        for t in (.05,.873):
            line([pocket(k,t,.058) for k in (u,u+.076)],.035,thread,5,1)
    del shirt
    bone='root'
    ring(0,0,104,16.68,12,.17,gold,lambda a:3*sin(a))
    for a in angles(21):
        oval((16.68*sin(a),-12*cos(a),104+3*sin(a)),(1.51,.53,1.51),gold,20,(0,0,a))
    line([(-16,-5,101),(-19.66,-7,92),(-20,-7,82)],.12,gold)
    for z in (96,91,86,82):oval((-20+4*bell(z-101,6),-7,z),(1.24,.51,1.24),gold)
    # Fit the shirt, pocket and skeleton together. Leave the belt and tail at hip width.
    def fox_frame(p,arm):
        x,y,z=p
        shoulder=.124*bell(z-136,14)+.052*bell(z-115,11)
        shoulder*=min(1,max(0,(151-z)/8),max(0,(z-104)/10))
        width=shoulder*(1-arm)+arm*(.031+.091*bell(z-136,15))
        return V((x*(1+width),y*(1+.53*width),z))
    for i,(p,weights_i) in enumerate(zip(verts,weights)):
        arm=sum(v for k,v in weights_i.items() if k.startswith(('arm','forearm','hand')))
        if arm or p[2]>1.04:
            p=fox_frame(V(p)*100,arm)*.01
        taper=bell(p[2]-.945,.165)*(1-arm)
        verts[i]=(p[0]*(1-.077*taper),p[1]*(1-.061*taper),p[2])
    for key,(parent,h,t) in bones.items():
        if key.startswith(('arm','forearm','hand')):
            bones[key]=(parent,fox_frame(h,1),fox_frame(t,1))
    bones['brush']=('root',(0,9,94),(25,18,109))
    bone=lambda p:blend('root','brush',(p[0]-4)/15)
    spine=smooth([(0,9,94,3),(10,17,94,5),(23,20,99,7),(32,20,111,8.2),(35,19,124,7.3),(41,18,134,5.42),(47,17,143,.05)],14)
    line([p[:3] for p in spine],[p[3] for p in spine],lambda i,j:ivory if i>61+2*sin(j*3) else fur,48,1)
    for j in range(630):
        i=random.randrange(8,73);a=j*2.39996
        pts=[]
        for l in range(11):
            x,y,z,w=spine[i+l]
            tangent=(V(spine[i+l+1][:3])-V(spine[i+l-1][:3])).normalized()
            direction=V((0,1,0))*cos(a)+tangent.cross(V((0,1,0)))*sin(a)
            pts.append(V((x,y,z))+direction*(w-.81+2.38*(l/10)**2))
        line(pts,[.72*(1-l/10)+.01 for l in range(11)],ivory if i>55 else (fur if j%3 else honey),6,1)

if theron:
    bone='chest'
    loft([(144,0,0,7.33,6.53),(147,0,0,6.38,6.21),(151.4,0,0,6.1,6.4)],knit,56)
    bone='head'
    for j in range(-8,9):
        q=j/8
        lock([(q*5,9,165),(q*5.63,11.45-2*q*q,161),
              (q*5.88,10.46-2.8*q*q,157),(q*5.46,7.26-2.4*q*q,153.8+.67*q*q+.23*sin(j))],
             [1.48,1.52,1.11,.17],13,2+abs(j)%3)
    scar=material('Old scar','D89470')
    face_mark([(1.53+.21*i,157.8+.164*i+.1*sin(i*.94)) for i in range(23)],
              [.012+.098*sin(pi*i/22)**.6 for i in range(23)],scar)
    for i in range(655):
        x=random.uniform(-5.8,5.8)
        z=151.6+.115*x*x+random.uniform(-.13,1.52)
        p=surface(x,z)
        if p.y!=-8:line([p,p+V((.035*x,-.06,-.19))],[.029,.003],tones[random.randrange(4)],4,1)
    for s in (-1,1):
        for j in range(9):
            t=j/9
            lock([(s*(.2+t),-10+5*t,169+5*t),(s*3,-10+6*t,172+3*t),
                  (s*(5.1+t),-8+8*t,171.6+2*t),(s*7.4,-4+8*t,168+2*t),(s*7.36,3+5*t,165)],
                 [.08,1.13,1.36,1.22,.14],15,2+j%4)
        lock([(s*5.8,6,164),(s*5,8,160),(s*4,7,154)],[3.12,3.21,.19],23)
        bone='forearm'+str(s)
        def bracer(t,a,pad=0):
            e,w=bones['forearm'+str(s)][1:]
            rad=np.interp(t,[.21,.36,.58,.77,1],[5.32,5.26,4.74,4.05,3.6])+pad
            return e.lerp(w,t)+V((sin(a)*rad,-cos(a)*rad,0))
        grid([[bracer(t,a) for a in angles(48)] for t in np.linspace(.23,1,22)],hide,flip=True)
        for t in (.23,.33,.84,.96):
            line([bracer(t,a,.06) for a in angles(48)+[tau]],.26,welt)
            oval(bracer(t,0,.27),(.38,.22,.38),brass)
        for a in (-.82,.82):line([bracer(t,a,.08) for t in np.linspace(.24,.96,15)],.092,thread)
        bone='head'
    bone='chest'
    line([(-5.4,1,149),(-6.8,-5,145),(-5.3,-9.12,141),(0,-12.23,133),(5.3,-9.12,141),(6.8,-5,145),(5.4,1,149)],.167,gold)
    ring_center=V((0,-12.54,130.3))
    line([ring_center+V((2.93*sin(a),0,2.93*cos(a))) for a in angles(48)+[tau]],.19,light,8,1)
    for s in [-1,1]:
        for j in range(3):
            line([(s*1.42,-12.59,127.82),(0,-12.65,129.45),(s*.31,-12.66,130+j*.45),(s*(2.72-j*.8),-12.66,130.5+j*1.16)],[.107,.27,.17,.055],gold)
    def sword(t):return V((12+.46*t,14.4,145+t))
    line([sword(-64),sword(-61),sword(-3),sword(0)],[.31,2.21,3.39,3.64],hide,32,3,.56)
    line([sword(t) for t in (0,2,13,16)],[1.54,1.31,1.39,1.73],hide,24)
    for t in range(1,16):ring(sword(t).x,14.4,145+t,1.44,1.48,.125,brass)
    line([sword(0)+V((k,0,-k*.46+.041*k*k)) for k in range(-7,8)],.75,gold)
    oval(sword(16),(2,1.8,2.04),gold)
    bone='root'
    loft([(100,0,0,17.85,12.4),(103,0,0,17.25,12.08),(106,0,0,16,11.74)],hide)
    for z,w,d in [(100,17.85,12.4),(106,16,11.74)]:ring(0,0,z,w,d,.16,welt)
    line([(-3,-12.5,101),(3,-12.5,101),(3,-12.5,105),(-3,-12.5,105),(-3,-12.5,101)],.31,brass,10,1)
    for s in (-1,1):
        def legs(p):
            if p[2]>83:return blend('thigh'+str(s),'root',(p[2]-83)/12)
            if p[2]>30:return blend('shin'+str(s),'thigh'+str(s),(p[2]-42)/10)
            return blend('foot'+str(s),'shin'+str(s),(p[2]-6)/7)
        bone=legs
        x=s*10.3
        leg=[(29,x,0,5.46,6.55),(38,x,0,5.76,6.53),(45,x,-.69,5.87,6.32),(49,x,-.62,5.96,6.88),(54,x,-.43,6.43,7.44),(59,s*10,.04,6.91,8.25),(67,s*9.64,0,7.94,9.52),(75,s*9.22,0,8.95,10.66),(83,s*8.91,.14,9.68,11.38),(89,s*8.77,.92,10.16,11.67),(94,s*8.4,1,9.78,10.42),(98,s*7.9,1,7.26,8.3)]
        courses=np.array(smooth(leg,5)).T
        def seam(z,a,extra=.09):
            xx,y,w,d=[np.interp(z,courses[0],v) for v in courses[1:]]
            return V((xx+s*(w+extra)*sin(a),y-(d+extra)*cos(a),z))
        for a in (1.17,1.29):
            line([seam(z,a) for z in range(35,92)],.105,rib,6,1)
        for z in np.arange(57.5,89,.72):
            line([seam(z,1.23,.126),seam(z+.43,1.23,.126)],.045,thread,4,1)
        # Individual arched knee bellows over a reinforced inset.
        for k in range(10):
            z=41.5+1.47*k
            line([seam(z+1.48*cos(a*1.42),a,.17) for a in np.linspace(-1.14,1.14,24)],.649,rib,10,1,.7)
        for k in [40.37,55.96]:
            line([seam(k+1.48*cos(a*1.42),a,.14) for a in np.linspace(-1.14,1.14,24)],.18,leather,7,1)
        # Boot shaft and tongue follow one surface. Compression folds lose
        # depth along the side seams and roll diagonally across the instep.
        shaft=np.array(smooth([(4,5.1,6.6),(9,4.86,6.2),(12,4.58,5.76),
                               (16,4.77,6.22),(20,5.13,6.45),(26,6.03,7.01),
                               (31,6.38,7.36),(35,6.3,7.11)],16)).T
        def upper(z,a,r=0):
            w,d=(np.interp(z,shaft[0],row) for row in shaft[1:])
            front=cos(a)
            for level,tilt,size in [(9.6,.9,.36),(11.8,-.85,.31),(14.1,.57,.23),(16.4,-.5,.12)]:
                h=z-level-tilt*s*sin(a)-.24*cos(2*a)
                r+=size*(.35+.65*front**2)*(bell(h,.53)-.63*bell(h-.74,.52))
            return V((x+(w+r)*sin(a),-(d+r)*front,z))
        grid([[upper(z,a) for a in angles(64)] for z in shaft[0]],boot)
        loft([(32,x,0,6.73,7.62),(32.3,x,0,6.86,7.73),(36,x,0,6.96,7.87),
              (37.7,x,0,6.91,7.84),(38,x,0,6.76,7.72)],cuff,64)
        for z in (32.1,37.91):
            ring(x,0,z,6.84,7.78,.147,welt)
            for a in angles(57):
                line([(x+6.94*sin(t),-7.89*cos(t),z+(.44 if z<35 else -.44)) for t in (a,a+.066)],.042,boot_thread,5,1)
        for k in (-1,1):
            line([upper(z,k*.51,.045) for z in np.linspace(14.6,32.25,44)],.09,welt,7,1)
            line([upper(z,k*1.84,.035) for z in np.linspace(7,32.3,64)],.085,welt,7,1)
            for z in np.arange(15.2,31.74,.68):
                line([upper(h,k*.553,.063) for h in (z,z+.38)],.035,boot_thread,5,1)
        for i in range(7):
            z=16+i*2.51
            for k in (-1,1):
                a=k*asin(1.68/np.interp(z,shaft[0],shaft[1]))
                p=upper(z,a,.1)
                oval(p,(.28,.135,.28),brass,10)
                oval(p+V((0,-.11,0)),(.154,.068,.154),sole,8)
                if i<6:
                    line([upper(z+2.51*u,a*(1-2*u),.23+.13*sin(pi*u)*k) for u in np.linspace(0,1,9)],.116,cord,7,1)
        # Rounded vamp over a thin stacked outsole with a raised welt.
        loft([(0,x,-5,5.39,12.29),(.22,x,-5,5.61,12.48),(1.64,x,-5,5.63,12.48),
              (1.97,x,-5,5.57,12.43)],sole,64)
        loft([(1.8,x,-5,5.45,12.31),(2.6,x,-5,5.53,12.19),(4.9,x,-5,5.48,11.93),
              (6.2,x,-4.73,5.32,11.23),(7.45,x,-3.18,5.11,9.44),(9,x,-1.52,4.89,7.61),
              (12,x,0,4.42,5.43)],boot,64,6)
        for z,w,d,r,col in [(.53,5.61,12.47,.085,welt),(1.78,5.58,12.45,.115,edge),(2.12,5.55,12.35,.217,welt)]:
            ring(x,-5,z,w,d,r,col)
        for a in angles(76):
            line([(x+5.59*sin(t),-5-12.39*cos(t),2.34) for t in (a,a+.048)],.048,boot_thread,5,1)
    # Broaden the shoulder girdle and straighten the waist while preserving the leg rig.
    for i,p in enumerate(verts):
        x,y,z=p
        strength=.21*bell(z-1.37,.169)+.164*bell(z-1.144,.098)
        if z>1.43:strength*=max(0,(1.53-z)/.1)
        if z<1.24:strength=max(strength,.157*min(1,max(0,(z-.55)/.18),max(0,(abs(x)-.17)/.036)))
        verts[i]=(x*(1+strength),y*(1+.47*strength),z)

if elf:
    # Shape the eyes and mouth in surface space, including lids, lashes and corneas.
    for i,p in enumerate(verts):
        x,y,z=V(p)*100
        if z<150 or y>-6:continue
        side=1 if x>0 else -1
        f=bell(abs(x)-3,2.33)*bell(z-162.4,1.76)
        x+=.182*(x-side*3)*f
        z+=.32*(z-162.4)*f
        z+=.184*(z-155)*bell(x,2.9)*bell(z-155,1.25)
        y+=.55*bell(x,1.34)*bell(z-158.11,1.63)
        verts[i]=tuple(V((x,y,z))*.01)
    bone='head'
    for j in range(-11,12):
        x=j*.54
        y=-10.62+.091*x*x
        h=165.65-.018*x*x+.14*sin(j*2)
        lock([(x*.63,-6,173),(x*.88,y+.42,170),(x,y-.17,167),(x+.15,y-.1,h)],
             [.34,.94,.64,.22],10,2+j%3)
    bone=hair_bind('fall')
    for j in range(-3,4):
        x=j*1.34
        lock([(x,9,165),(x,11,154),(x,15,141),(x,17,121),(x,20,104),(x,20,88+abs(j))],
             [1.9,2.05,1.98,1.99,1.59,.09],18,2+(j%3))
    for s in [-1,1]:
        bone=hair_bind('fall')
        for j in range(14):
            a=(j+.2)*1.42/14
            x=cos(a);y=sin(a)
            z=90+4*sin(a*6)+3*cos(j*6.32)
            lock([(s*6*x,5+5*y,166),(s*8*x,3+8.32*y,158),(s*9*x,6+6*y,149),
                  (s*11*x,11+4*y,140),(s*13*x,13+4*y,123),(s*14*x,16+4*y,102),
                  (s*14.7*x,17+4*y,z)], [2,2.04,2.34,2.14,1.95,1.78,.1],15,2+j%4)
        fine_braid([(s*x,y,z) for x,y,z in [(6,1,168),(8,3,161),(9,6,151),(12,10,141),(14,13,130),(15,15,116),(16,17,93)]],[1.28,1.27,1.29,1.2,1.14,.98,.39],8)
        for x,y,z,r in [(8.85,6,151,1.92),(12,10,141,1.82),(14,13,130,1.66),(15,15,116,1.52),(15.83,16.8,97,1)]:
            for dz in (-.32,.32):ring(x*s,y,z+dz,r,r,.155,gold)
        bone='head'
        for j in range(3):
            oval((s*(8.09+.36*j),-1.24,158.64+.44*j),(.29,.32,.31),gold)
        bone='forearm'+str(s)
        e,w=bones[bone][1:]
        rows=[]
        for t in np.linspace(.15,1.04,58):
            center=e.lerp(w,t)
            row=[]
            for a in angles(76):
                r=4.97+3.38*t**4+.47*sin(9*a+.4*t)*t*t
                row.append(center+V((r*sin(a),-r*cos(a),.81*sin(5*a)*t**4)))
            rows.append(row)
        grid(rows,knit,flip=True)
        for row in rows[-4::3]:line(row+[row[0]],.102,light,6,1)
        bone='hand'+str(s)
        for j in (2,4):
            p=joint_maps[s][j,1].lerp(joint_maps[s][j,2],.47)
            ring(p.x,p.y,p.z,.94,.91,.139,gold)
        bone='foot'+str(s)
        x=10.3*s
        oval((x,-3.74,2.32),(4.33,10.26,2.37),skin,36)
        oval((x,-.27,4),(3.79,5.8,3.89),skin,30)
        oval((x,-10.67,1.89),(4.74,4.16,1.84),skin,28)
        for j in range(5):
            oval((x+s*(j*1.76-3.57),-14.77+.45*j,1.23),(1.09-.077*j,2.48-.22*j,1.21-.104*j),skin,20)
        bone=lambda p:blend('foot'+str(s),'shin'+str(s),(p[2]-6)/7)
        loft([(3,x,1,3.32,4.11),(9,x,0,3.46,4.32),(17,x,0,4.03,4.8),(28,x,0,5.19,5.79)],skin)
    bone='chest'
    for j in range(4):ring(0,0,145.9+j*1.3,6.59-.26*j,6.47-.13*j,.34,gold,lambda a:-.47*cos(a))
    garment([(11,30.4,22),(24,28,20),(57,23,17.4),(85,20.86,14.59),(94,19.96,14),(102,17.76,13.54),(107,15.38,11.56)],plate)
    bone=body
    def corset(a,t,pad=0):
        w=12.81+12*(t-.55)**2+pad-.94*max(0,1-5*t)
        d=9.69+9.69*(t-.55)**2+pad-1.32*max(0,1-5*t)
        return V((w*sin(a),-d*cos(a),104+20*t-1.03*cos(2*a)))
    rows=[[corset(a,t) for a in angles(100)] for t in np.linspace(0,1,40)]
    grid(rows,hide)
    for row in (rows[0],rows[-1]):line(row+[row[0]],.22,edge,8,1)
    for a in angles(12):line([corset(a,t,.08) for t in np.linspace(0,1,18)],.12,edge,7,1)
    for s in [-1,1]:
        for i in range(8):
            t=.06+.11*i
            oval(corset(pi+s*.21,t,.14),(.31,.21,.31),gold)
            line([corset(pi+s*.21*(1-2*u),t+.11*u,.19) for u in np.linspace(0,1,7)],.114,welt)
    # Light frame, fitted waist.
    for i,(x,y,z) in enumerate(verts):
        v=min(1,max(0,(1.55-z)/.15))
        verts[i]=(x*(1-v*(.088+.084*bell(z-1.14,.11))),y*(1-.056*v),z)

if pixie:
    # Keep the original facial UVs and move the lid, eyeball and lashes together.
    for i,p in enumerate(verts):
        x,y,z=V(p)*100
        if y<-6 and z>152:
            side=1 if x>0 else -1
            f=bell(abs(x)-3,2.55)*bell(z-162.4,1.82)
            x+=.21*(x-side*3)*f
            z+=.43*(z-162.4)*f
            verts[i]=tuple(V((x,y,z))*.01)
    for i in {v for f,m in zip(faces,mids) if m==knit for v in f}:
        x,y,z=V(verts[i])*100
        if abs(x)<7 and z>144:
            x*=1-.14*min(1,(z-144)/3)
            y*=1-.15*min(1,(z-144)/3)
        if abs(x)>17 and z<132:
            sign='1' if x>0 else '-1'
            a,b=bones[('arm' if z>109.5 else 'forearm')+sign][1:]
            pivot=a.lerp(b,(z-a.z)/(b.z-a.z))
            ease=min(1,(132-z)/9,(abs(x)-17)/3)*(.17+.11*bell(z-85,6))
            x+=ease*(pivot.x-x)
            y+=ease*(pivot.y-y)
        verts[i]=tuple(V((x,y,z))*.01)
    mids[:]=[skin if m==knit else m for m in mids]
    # Tapered, center-parted fall. Hair chains respond to the head turn.
    bone=hair_bind('fall')
    for j in range(35):
        a=-1.52+3.04*j/34
        x=sin(a);d=cos(a)
        end=83+10*x*x+2.1*sin(j*2.36)
        lock([(6*x,4+5*d,166),(8.2*x,3+9*d,158),(9*x,5+7*d,151),
              (10.5*x,10+4*d,143),(10.8*x,12+4*d,133),(11.3*x,13+3*d,117),
              (10.6*x,16.8+3*d,101),(9.8*x,21+3*d,end+4),(9.5*x,24+3*d,end)],
             [1.83,1.92,1.87,1.77,1.72,1.62,1.49,.84,.03],11,random.choice([2,3,3,4,7,8]))
    for s in (-1,1):
        bone='head'
        for j in range(4):
            lock([(s*1.3,-10,169.6+j*.36),(s*5.7,-8.1,167+j*.44),
                  (s*7.8,-3.8,164+j*.55),(s*8,1.4,163+j*.19),(s*8.1,4.1,157)],
                 [.2,.74,.62,.57,.14],12,2+j)
    petals=[material('Silk petal',c,0,.43,.075) for c in
            ('FFF5E7','F9E7E7','EEE2F1','FCE9D7','F5DADA','FFFAF0')]
    for m in petals:
        shader=mats[m].node_tree.nodes.get('Principled BSDF')
        shader.inputs['Sheen Weight'].default_value=.38
        shader.inputs['Subsurface Weight'].default_value=.062
        shader.inputs['Subsurface Scale'].default_value=.00025
    midrib=material('Pearl filament','FFF6DE',.14,.35,.14)
    def petal(root,tip,width,normal,col,curl=1.8):
        p,q=V(root),V(tip)
        axis=(q-p).normalized()
        right=V(normal).cross(axis).normalized()
        n=axis.cross(right)
        rows=[]
        for t in np.linspace(0,1,17):
            w=width*(.012+sin(pi*t**1.15)**.81)
            center=p.lerp(q,t)+n*(curl*sin(pi*t)+2.15*t**3)
            row=[]
            for u in np.linspace(-1,1,13):
                relief=w*(.075*exp(-abs(u)*10)-.235*u*u+.018*cos(15*u+2*t)+.024*sin(8*u-t))
                row.append(center+right*(u*w)+n*relief)
            rows.append(row)
        grid(rows,col,False)
        line([r[6]+n*.018 for r in rows],[.007+.058*sin(pi*i/16) for i in range(17)],midrib,5,1)
    # A closed ivory lining beneath staggered whorls of individually cupped petals.
    bone=body
    loft([(96,0,0,16.7,12.6),(106,0,0,15.1,11.32),(114,0,0,13.1,9.95),
          (124,0,-.34,14.87,11.04),(132,0,-.71,15.52,11.46),(137,0,0,16.73,10.09)],knit,64,4,
          lambda a,z:min(1,max(0,(z-132)/5))*(1.72-3.2*max(0,cos(a))**12))
    for level,w,d,z2,w2,d2,count,span in [(138,16,10.4,119,14.6,11.4,14,4.4),(126,15,11.9,106,15,12,15,3.86)]:
        for j,a in enumerate(angles(count)):
            b=a+.47*tanh(4*sin(a))+.1*cos(3*a)
            petal((w*sin(b),-d*cos(b),level-2.8*max(0,cos(b))**12),
                  (w2*sin(a),-d2*cos(a),z2-2+2.55*sin(3*a)),span*1.11,(sin(a),-cos(a),0),petals[j%4],3.08)
    for s in [-1,1]:
        bone='chest'
        for j,a in enumerate(np.linspace(-1.87,1.87,8)):
            petal((s*10.5,2*sin(a),144.9),(s*(17.7+6.8*cos(a)),8*sin(a),136.4-1.5*cos(a)),
                  3.76,(s*.4,sin(a),1),petals[j%4],2.35)
    def skirt_bind(p):
        return blend('root','hem',(107-p[2])/62)
    bones['hem']=('root',(0,0,107),(0,0,45))
    bone=skirt_bind
    loft([(45,0,0,27,22),(62,0,0,25,20.5),(82,0,0,21.9,17),(96,0,0,17.45,13.1),
          (108,0,0,14.65,11.3)],knit,76,4,lambda a,z:1.1*cos(5*a))
    for tier,(z,r,d,drop,count,width) in enumerate([(68,25,20,30,21,6.9),(81,22,17.5,28,19,6.65),
                  (93,19,14.6,25,17,6.26),(103,15.6,12.2,22,15,5.6),(112,13.2,10,18,14,4.9)]):
        for j in range(count):
            a=(j+.51*tier)*tau/count
            b=a+.19*sin(j*1.75+tier)+.11*cos(3*a)
            flare=8.1+1.69*cos(4*a)
            petal((r*sin(a),-d*cos(a),z),(sin(b)*(r+flare),-cos(b)*(d+flare),
                  z-drop+3.5*sin(3*a+tier)+1.65*cos(7*a)),width*1.12,(sin(a),-cos(a),0),
                  petals[random.choice([0,0,1,1,2,3,5])],3.9)
    for s in (-1,1):
        bone=lambda p:blend('foot'+str(s),'shin'+str(s),(p[2]-6)/7)
        x=s*10
        loft([(3,x,1,3.08,3.69),(9,x,0,3.15,3.57),(16,x,0,3.29,4.13),(28,x,1.23,4.88,5.81),
              (34,x,.9,5.35,6.22),(43,x,-.38,4.91,5.14),(49,x,-.67,5.05,5.63),(61,x,0,5.92,7)],skin,40,4)
        bone='foot'+str(s)
        oval((x,-3.74,2.68),(3.89,9.93,2.28),skin,30)
        oval((x,-.41,4.5),(3.45,5.27,3.58),skin,28)
        oval((x,-10.21,2.13),(4.09,4.24,1.8),skin,26)
        for j in range(5):
            oval((x+s*(j*1.53-3.11),-14.36+.43*j,1.63),(.98-.075*j,2.38-.2*j,1.11-.102*j),skin,16)

    # Each membrane has its own hinge. Veins and flecks share the cambered surface.
    violet=material('Iris tracery','A879DA',.18,.34,.24)
    opal=material('Opal glints','FFE1FF',.1,.24,.85)
    membrane=material('Wing membrane','FFFFFF',.12,.29,.26)
    tree=mats[membrane].node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Alpha'].default_value=.48
    film=bpy.data.images.new('Iridescent lilac',width=512,height=256,alpha=False)
    v,u=np.mgrid[-1:1:256j,0:1:512j]
    phase=np.sin(13*u+3*v+1.7*np.sin(4*v-4*u))
    edge_glow=.16*np.abs(v)**5+.042*np.sin(30*v-8*u)
    rgba=np.stack([.79+.118*phase+edge_glow,.63+.09*np.cos(12*u-4*v)+edge_glow,
                   .91-.062*phase+edge_glow,np.ones_like(u)],axis=-1)
    film.pixels.foreach_set(np.clip(rgba,0,1).astype('f').ravel())
    film.pack()
    tab=tree.nodes.new('ShaderNodeTexImage');tab.image=film
    for channel in ('Base Color','Emission Color'):tree.links.new(tab.outputs[0],bs.inputs[channel])
    for s in (-1,1):
        for upper in (True,False):
            bone=('upperWing' if upper else 'lowerWing')+str(s)
            z0=131 if upper else 128
            bones[bone]=('chest',(s*6,7,z0),(s*51,16,z0+(22 if upper else -24)))
            def wing(t,u):
                span=(63 if upper else 58)*t
                width=(13.1 if upper else 9.6)*(.002+sin(pi*t**1.12)**.83)
                center=z0+(32*t+4.7*sin(pi*t) if upper else -38*t+5*sin(pi*t))
                x=6+span+u*width*(-.49 if upper else .37)
                y=7+17*t+3.9*sin(pi*t)+width*(u*u*.19+.056*sin(12*u+6*t))
                return V((s*x,y,center+width*u))
            rows=[[wing(t,u) for u in np.linspace(-1,1,29)] for t in np.linspace(0,1,69)]
            first=len(verts)
            grid(rows,membrane,False,flip=s<0)
            for i in range(69):
                for j in range(29):fiber_uv[first+29*i+j]=(.004+.992*i/68,.004+.992*j/28)
            for u in [-1,0,1]:
                line([wing(t,u) for t in np.linspace(0,1,69)],[.23-.16*t for t in np.linspace(0,1,69)],violet,7,1)
            for k in [-1,1]:
                for j in range(5):
                    t=.095+.149*j
                    line([wing(t+.184*v,k*v**1.48) for v in np.linspace(0,1,21)],
                        [.105-.065*v for v in np.linspace(0,1,21)],violet,6,1)
                    line([wing(t+.11+.146*v,k*(.45+.08*sin(v*pi))) for v in np.linspace(0,1,13)],.043,opal,5,1)
            rng=random.Random(91+upper)
            for j in range(99):
                p=wing(rng.uniform(.13,.963),rng.uniform(-.96,.96))
                r=.048+.211*rng.random()**3
                oval(p,(r,.11,r),opal,8)
    # Delicate proportions, preserving the width of the wing silhouette.
    for i,(x,y,z) in enumerate(verts):
        if not any('Wing' in k for k in weights[i]):
            fade=min(1,max(0,(1.54-z)/.115))
            verts[i]=(x*(1.075-.154*fade),y*(1.055-.114*fade),z)

# Assemble a single smooth skinned mesh and a reusable skeleton.
mesh=bpy.data.meshes.new(name_arg)
mesh.from_pydata(verts,[],faces);mesh.update()
ob=bpy.data.objects.new(name_arg+' • '+season,mesh);sc.collection.objects.link(ob)
for m in mats:mesh.materials.append(m)
uv_layer=mesh.uv_layers.new(name='UVMap')
uv_layer.data.foreach_set('uv',np.array(uvs+[(0.,0.)]*(len(mesh.loops)-len(uvs)),dtype=np.float32).ravel())
for loop in mesh.loops:
    if loop.vertex_index in fiber_uv:
        uv_layer.data[loop.index].uv=fiber_uv[loop.vertex_index]
mesh.polygons.foreach_set('material_index',mids)
mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
# Cylindrical UVs on each limb, with the wrap confined to the inside seam.
# Assign per corner so no triangle extends across a whole texture at the seam.
def cloth_uv(p,mat):
    x,y,z=100*p;side=1 if x>=0 else -1
    cx=cy=0;repeats=7;scale=13
    if mat==knit:
        scale=10
        if abs(x)>14 and z<143:
            start,end=(bones['arm'+str(side)][1:] if z>109.5 else bones['forearm'+str(side)][1:])
            f=min(1,max(0,(z-start.z)/(end.z-start.z)))
            cx,cy,_=start.lerp(end,f)
            repeats=3
        elif z>144:repeats=4
    elif mat in (boot,cuff):
        cx=side*10.3
        cy=-5*min(1,max(0,(11-z)/6))
        repeats=4 if mat==boot else 3
        scale=11
    elif mat in (pants,rib) and z<84 or mat==hide and z<40:
        cx=side*10;repeats=4
    return repeats*atan2(x-cx,cy-y)/tau,z/scale,repeats
cloth_uvs={}
for poly in mesh.polygons:
    mat=poly.material_index
    if mat not in (knit,pants,plate,hide,rib,burnish,boot,cuff):continue
    origin=None
    for index in poly.loop_indices:
        vi=mesh.loops[index].vertex_index
        if vi not in cloth_uvs:cloth_uvs[vi]=cloth_uv(mesh.vertices[vi].co,mat)
        u,v,n=cloth_uvs[vi]
        if origin is None:origin=u
        u+=n*round((origin-u)/n)
        uv_layer.data[index].uv=(u,v)
rig=bpy.data.armatures.new(people)
actor=bpy.data.objects.new(name_arg,rig);sc.collection.objects.link(actor)
bpy.context.view_layer.objects.active=actor;actor.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,h,t) in bones.items():
    b=rig.edit_bones.new(name)
    b.head=V(h)*.01;b.tail=V(t)*.01
    if parent:b.parent=rig.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
groups={name:ob.vertex_groups.new(name=name) for name in bones}
for i,w in enumerate(weights):
    for name,f in w.items():
        if f>0:groups[name].add([i],f,'REPLACE')
ob.parent=actor;ob.modifiers.new('Deform','ARMATURE').object=actor
# Scale rest geometry and rig together, retaining centimeter-scale IK calculations.
factor=height/(184 if pixie else 175.5)
actor.scale=(factor,)*3
sc.render.fps=60;sc.frame_start=0;sc.frame_end=360
def pose(name,rot=(0,0,0),offset=(0,0,0),scale=(1,1,1)):
    p=actor.pose.bones[name];q=p.bone.matrix_local.to_quaternion()
    p.rotation_quaternion=q.inverted()@Euler(tuple(radians(x) for x in rot)).to_quaternion()@q
    p.location=q.inverted()@(V(offset)*.01);p.scale=scale
    for k in ('rotation_quaternion','location','scale'):p.keyframe_insert(k,frame=frame)
def load_shift(t):
    # Slow in/out at the supporting leg, quicker transit through centre.
    return tanh(1.38*sin(t+.59))/tanh(1.38)
def gesture(t):
    look=load_shift(t-.83)
    return (.97*sin(t*2)-1.47*look,2.38*sin(t-.67),12.6*look-2.33*sin(2*t-.83))
def leg_pose(s,delta,rootq):
    # Analytic two-bone IK. Ankles and foot heading stay fixed in world space.
    suffix=str(s)
    hip,knee=[V(p) for p in bones['thigh'+suffix][1:]]
    ankle=V(bones['foot'+suffix][1])
    root=V(bones['root'][1])
    start=root+delta+rootq@(hip-root)
    target=ankle+V((s*1.88,s*2.32,0))
    direction=target-start
    span=direction.length
    axis=direction.normalized()
    femur=(knee-hip).length; tibia=(ankle-knee).length
    along=(span**2+femur**2-tibia**2)/(2*span)
    assert span < femur+tibia
    bend=V((s*.19,-1,0))
    normal=(bend-axis*bend.dot(axis)).normalized()
    joint=start+axis*along+normal*sqrt(max(0,femur**2-along**2))
    q1=(knee-hip).rotation_difference(joint-start)
    q2=(ankle-knee).rotation_difference(target-joint)
    q3=Quaternion((0,0,1),radians(10*s))
    for name,q in [('thigh',rootq.inverted()@q1),('shin',q1.inverted()@q2),('foot',q2.inverted()@q3)]:
        pose(name+suffix,[degrees(v) for v in q.to_euler()])
# Damped angular inertia. Pre-roll to periodic equilibrium, then bake to the rig.
# Each successive link follows the previous one with a softer spring.
states={name:[(V((0,0,0)),V((0,0,0))) for pt in knots[:-1]] for name,knots in chains.items()}
def follow(h,t):
    pitch,roll,yaw=gesture(t)
    result={}
    for name,chain in states.items():
        back=not name.startswith('curl')
        direction=1 if back else -1
        parent=V((pitch,roll,yaw))
        for index,(angle,speed) in enumerate(chain):
            stiffness={'curlL':15,'curlR':13.6,'fall':11.4,'plait':10.1,'veilL':9.5,'veilR':12.2}[name]-1.23*index
            goal=V((pitch*.42,roll*.32,yaw*(.79-.22*index)))
            accel=(goal-angle)*stiffness**2-speed*(1.38*stiffness)
            speed+=accel*h;angle+=speed*h
            rot=angle-parent
            swing=(yaw-angle.z)*direction
            result[name+str(index)]=(rot.x,rot.y+.39*swing,rot.z)
            parent=angle
    return result
for tick in range(-720,721):
    t=tick*tau/720
    motion=follow(1/120,t)
    if tick<0 or tick%2:continue
    frame=tick//2
    breath=sin(2*t-.29)
    lead=load_shift(t);lag=load_shift(t-.24)
    if pixie:
        pose('root',(1.5*breath,1.6*sin(t),2*lead),(1.8*sin(t),.7*breath,3.4*sin(3*t)+.33*sin(12*t)))
        pose('chest',(-2+.85*breath,-1.7*sin(t-.4),-2.1*lag))
        pose('head',gesture(t))
        pose('hem',(2.7*sin(3*t-.85),2.3*sin(t-.65),1.4*sin(2*t)))
        for key,rotation in motion.items():pose(key,rotation)
        for s in (-1,1):
            key=str(s)
            pose('upperWing'+key,(0,0,s*(12+27*sin(12*t))))
            pose('lowerWing'+key,(0,0,s*(11+22*sin(12*t-.52))))
            pose('arm'+key,(2.1*sin(2*t+s),-s*(13+2.4*sin(3*t-.4)),0))
            pose('forearm'+key,(-7+2.2*breath,-s*8,0))
            pose('hand'+key,(8,s*(14+4*breath),s*12))
            pose('thigh'+key,(-4+s*4.6+1.4*breath,4*s,0))
            pose('shin'+key,(7+3*s+1.6*sin(3*t-.5),2*s,0))
            pose('foot'+key,(57+4*sin(2*t),-3*s,s*8))
            closed=max(bell(frame-k,3.1) for k in (41,202,302))
            pose('blink'+key,offset=(0,-.062*closed,-1.23*closed))
            pose('gaze'+key,(1.35*breath,0,4.2*lag))
        continue
    # Contrapposto with counter-rotation and a small drop between footfalls.
    delta=V((3.51*lead+.44,.52*sin(t-.1),-.95+.31*lead**2))
    pelvis=(.44*sin(2*t),-2.29*lead,2.9*lead)
    rootq=Euler(tuple(radians(a) for a in pelvis)).to_quaternion()
    pose('root',pelvis,delta)
    pose('chest',(.96*breath,4.48*lag,-4.6*lag+1.12*sin(t-.39)),(-.27*lead,0,.32*breath))
    pose('head',tuple(.21*a for a in gesture(t)) if male else gesture(t))
    if fox:pose('brush',(4*sin(t),5*sin(t-.7),7*sin(2*t)))
    for key,rotation in motion.items():pose(key,rotation)
    for s in [-1,1]:
        leg_pose(s,delta,rootq)
        shoulder=load_shift(t-.41)
        trailing=load_shift(t-.64)
        pose('arm'+str(s),(2.4*s*shoulder+.62*breath, -2.67*shoulder-.95*s,1.36*sin(t-.4)))
        pose('forearm'+str(s),(-1.86-1.37*s*trailing-1.02*breath,.83*sin(t+.54*s),1.32*trailing))
        pose('hand'+str(s),(1.48*sin(t+.66),1.67*load_shift(t-.77),1.55*sin(t-.94)))
        closed=max(bell(frame-k,2.98) for k in (28,191,309))
        pose('blink'+str(s),offset=(0,-.062*closed,-.95*closed))
        pose('gaze'+str(s),(1.35*sin(2*t-.19),0,5.2*load_shift(t-.46)-2.5*lag))
actor.animation_data.action.name=name_arg+' idle'
sc.frame_set(0)
path=out/(name_arg.lower()+'.glb')
print(name_arg,len(verts),len(faces),flush=True)
del verts,faces,weights,mids,fiber_uv,cloth_uvs,vs,bvh,roll_edges
import gc
gc.collect()
bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_visible=True,export_animations=True,export_frame_range=True,export_animation_mode='ACTIVE_ACTIONS',export_force_sampling=True,export_yup=True)
# Blender 4.3 exports a bump height image as a tangent normal map and
# drops the multiply node's tint. Encode the glTF equivalents explicitly.
def pack_fibers(path):
    import struct,json
    raw=path.read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size])
    for mat in doc['materials']:
        name=mat.get('name','')
        if pixie:
            mat['doubleSided']=True
            if name.startswith('Wing membrane'):
                mat['alphaMode']='BLEND'
                mat['pbrMetallicRoughness'].setdefault('baseColorFactor',[1,1,1,1])[3]=.49
        if name in cloth_colors:
            mat['pbrMetallicRoughness']['baseColorFactor']=cloth_colors[name]
        if not name.startswith('Copper fiber'):continue
        col=copper[int(name.split('.')[1]) if '.' in name else 0]
        mat.pop('normalTexture',None)
        pbr=mat['pbrMetallicRoughness']
        pbr['baseColorFactor']=[(int(col[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
    # All duplicate texture entries share the same image payload.
    chunk=json.dumps(doc,separators=(',',':')).encode()
    chunk+=b' '*(-len(chunk)%4)
    path.write_bytes(raw[:8]+struct.pack('<II',len(raw)+len(chunk)-size,len(chunk))+raw[16:20]+chunk+raw[20+size:])
pack_fibers(path)
import base64
page=(root/'tools/seasonal-preview.html').read_text(encoding='utf-8-sig')
page=page.replace('CHARACTER_NAME',name_arg).replace('PEOPLE',people).replace('SEASON',season)
(art/(name_arg+'.html')).write_text(page.replace('ROWAN_MODEL',base64.b64encode(path.read_bytes()).decode()),encoding='utf-8')
sc.world=bpy.data.worlds.new('Dusk');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.102,.117,.122,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.68
def aim(obj,target):obj.rotation_euler=(V(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def softbox(p,power,size,color):
    bpy.ops.object.light_add(type='AREA',location=p)
    l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.data.color=color;aim(l,(0,0,1.18*factor))
softbox((-2,-3,3.5),178,2.24,(1,.81,.64))
softbox((2.5,-2,2.1),62,2.1,(.63,.79,1))
softbox((.5,1.4,2.5),133,1.55,(1,.53,.21))
bpy.ops.object.camera_add()
cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=2;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
cam.location=(1,-4,1.15)
aim(cam,(0,0,height*.005))
cam.data.ortho_scale=height*.0117
sc.render.resolution_x,sc.render.resolution_y=600,924
if pixie:
    cam.location=(.69,-4,.39)
    aim(cam,(0,0,.119))
    cam.data.ortho_scale=.306
    sc.render.resolution_x,sc.render.resolution_y=900,1000
del page
gc.collect()
sc.cycles.samples=3
sc.cycles.use_denoising=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(art/(name_arg+'.blend')))
sc.render.filepath=str(art/(name_arg+('-3D.png' if pixie else '.png')))
if 'FINISHED' in bpy.ops.render.render(write_still=True):
    sys.path.insert(0,str(root/'tools'))
    from character_catalog import publish
    publish(characters)

