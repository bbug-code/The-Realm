# Run with Blender 4.3 in background mode from the project root.
import bpy, sys, os, random
from pathlib import Path
from math import *
from mathutils import Vector as V, Quaternion, Euler, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
root=Path(__file__).resolve().parents[1]
art=root/'source-art/characters'
out=root/'game/characters/rowan_real'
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
skin=material('Honey','D59A79')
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
        rows.append([V(p[:3])+max(.005,p[3])*(flat*normal*cos(a)+v*sin(a)) for a in angles(n)])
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
for fn,amount in [('caucasian-female-young',.72),('african-female-young',.12),('asian-female-young',.16),('l-ear-shape-pointed',1),('r-ear-shape-pointed',1)]:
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
    tip=max(0,(abs(x)-6.7)/1.48)**2*max(0,min(1,(z-159.3)/4.2))**2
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
            if z<153:bone=lambda pt:blend('chest','head',(pt[2]-146)/7)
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
img.pixels.foreach_set(pix.flatten());img.update();img.pack()
nodes=mats[facecol].node_tree;shader=nodes.nodes.get('Principled BSDF')
texnode=nodes.nodes.new('ShaderNodeTexImage');texnode.image=img
nodes.links.new(texnode.outputs[0],shader.inputs['Base Color'])
shader.inputs['Subsurface Weight'].default_value=.084
shader.inputs['Subsurface Scale'].default_value=.0026
shader.inputs['Specular IOR Level'].default_value=.28
sclera=material('Sclera','E6D3C3',0,.31)
liner=material('Warm chestnut eyeliner','905334',0,.71)
rays=[material('Iris fleck',h,0,.27) for h in ['325748','739776','878D50','537A56','466454']]
for s in [-1,1]:
    pos=transform((eye[0]*s,0,162))
    blink='blink'+str(s);gaze='gaze'+str(s)
    bones[blink]=('head',pos,pos+V((0,0,1)))
    bones[gaze]=('head',pos,pos+V((0,0,1)))
    bone=gaze
    oval(pos,(1.6,1.61,1.59),sclera,40)
    def cornea(x,z,depth=0):
        return pos+V((x-.047*s,-sqrt(1.623**2-(x-.047*s)**2-z*z)-depth,z+.018))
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
        for k in range(3):
            f=.06+.32*k+.052*sin(4.7*j+s)
            v=V(a).lerp(V(b),f)
            t=(j+f)/35
            length=(.29+.48*sin(pi*t**1.38)**.74+variation)*(1-.18*k)
            fan=.08+.71*t+.045*sin(2.7*j+2*k)
            reach=V((s*fan,-.68,.95-.28*t)).normalized()*length
            arc=V((0,-.098,-.072))*length
            line([v,v+.28*reach+arc,v+.68*reach+arc,v+reach],
                 [.015,.013,.008,.0015],ink,5,2)
    bone='head'
    # Embossed leaf pendants and two delicate ear cuffs.
    pos=V((s*7.94,-1.23,158.54))
    oval(pos,(.35,.31,.35),gold)
    line([pos,pos+V((s*.44,-.6,-2.8))],.057,light)
    blade(pos+V((s*.44,-.6,-2.2)),pos+V((s*.76,-.7,-5.68)),.64,gold)
    oval(pos+V((s*.52,-.88,-3.34)),(.23,.15,.47),gem)
# Place fine brow hairs directly on the skin.
from mathutils.bvhtree import BVHTree
bvh=BVHTree.FromPolygons([V(p)*100 for p in verts],faces[:skin_faces])
def surface(x,z,offset=.035):
    p=bvh.ray_cast(V((x,-30,z)),V((0,1,0)))[0]
    return V((x,p.y-offset if p else -8,z))
brow=material('Brow','592A1F');tones_brow=material('Brow tip','884B2D')
for s in [-1,1]:
    bone='head'
    for j in range(165):
        u=j/165;x=1.14+3.91*u
        # Relaxed portrait brow: straight rising body and a late tapered arch.
        def arch(v):return 164.54+.66*v-5.1*max(0,v-.64)**2
        w=.68*(1-u**2.2)
        strand=random.uniform(-.48,.43)
        run=.09+.35*(1-exp(-8*u))
        pts=[surface(s*(x+t*run),arch(u+t*run/3.91)+w*(strand+.52*(t-.5)*exp(-6*u))+.035*sin(t*pi),.028+random.random()*.02) for t in (0,.48,1)]
        line(pts,[.025,.038*(1-.62*u),.005],brow if j%4 else tones_brow,4,2)
# Hair locks share a smooth tapered spine. Fine fibers run along the exterior.
tones=[material('Auburn strand',h,0,.48) for h in ['411E19','62291C','813520','9F4625','B75732','C36B3F','71301A']]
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
copper=['522219','64281A','772F1B','89381F','9B4223','AE522D','C06A3D','82341E','933B1C']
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
# Separate skinned guides keep the roots fixed while the lengths lag a turn.
chains={'fall':[(0,8,162),(0,11,148),(0,14,133),(0,15,111)],
        'plait':[(0,8,162),(0,11,148),(0,14,133),(0,15,111)],
        'curlL':[(6,-6,163),(7,-7,155),(7,-7,145)],
        'curlR':[(-6,-6,163),(-7,-7,155),(-7,-7,145)]}
for side in ('L','R'):
    chains['veil'+side]=chains['fall']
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
    for j in range(333):
        q=(j+random.random())/333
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
    bone=hair_bind('fall')
    # Fine hair sheet wrapping the back and temples, from crown to tapered ends.
    def fall(a,t):
        edge=cos(a);rear=sin(a)
        wave=.29*sin(9*a+.093*t)+.11*sin(18*a-.08*t)
        shape=[(2.3,2.1,4.01,174.06),(5.73,2.96,5.34,171.2),
               (7.81,3.16,8.17,166.3),(8.79,3.13,9.38,161.06),(9.31,4.13,9.16,154),
               (10.15,6.1,8.73,146),(11.23,8.3,7.63,137),(10.13,10.74,5.51,128.42),
               (11.53,10.11,4.97,115.78+4.52*edge),(11.28,10.54,4.1,100.61+10.14*edge+2.08*sin(19*a))]
        r,y,d,z=smooth(shape,5)[t]
        # Tuck the vertical fall beneath the swept hair above the ear.
        inset=min(1,max(0,(z-156)/6))
        v=V((s*(r+wave-1.49*inset)*edge,y+(d+wave-.8*inset)*rear,z))
        v.x+=s*edge*(.54*sin(t*.26+3*a)+.36*sin(a*6+t*.32+s))
        v.y+=edge*max(0,min(1,(157-z)/11))*2.65
        v.z+=edge*max(0,(125-z)/24)*3*sin(a*12+s)
        v.z+=max(0,(121-z)/21)**2*(4+2.4*sin(41*a+s)+1.2*sin(76*a))
        return v
    drape=[[fall(a,t) for a in np.linspace(0,pi/2,62)] for t in range(46)]
    grid(drape,tones[3],False,flip=s<0)
    # Overlapping locks peel away from the fall at staggered lengths.
    for j in range(15):
        mid=(j+.53)*3.96
        phase=random.uniform(0,tau)
        end=random.uniform(38,44.95)
        section=[]
        for i in range(37):
            u=i/36; h=10+u*(end-10); k=int(h)
            w=(2.6+.75*sin(phase))*(1-u**4)**.68+.015
            row=[]
            for l in range(11):
                a=l/5-1
                q=min(60.99,max(0,mid+a*w+1.75*sin(u*7+phase)*sin(pi*u)))
                b=int(q)
                def at_row(r):return r[b].lerp(r[b+1],q-b)
                p=at_row(drape[k]).lerp(at_row(drape[k+1]),h-k)
                normal=V((s*cos(q*pi/122),sin(q*pi/122),0))
                p+=normal*((.53-.38*a*a+.25*sin(phase+u*9))*sin(pi*u)**.65-.065+.38*u**7)
                p.z-=u**6*(3+2.8*cos(phase))
                row.append(p)
            section.append(row)
        grid(section,tones[random.choice([2,3,3,4,7,8])],False,flip=s<0)
        for l in (1,4,7,9):
            fleece([r[l]+V((0,.035,0)) for r in section],random.uniform(.009,.022),tones[random.randrange(2,7)])
    for j in range(195):
        f=(j+random.random())/195*61;k=int(f)
        sweep=[]
        bias=random.uniform(-.018,.46)
        for t,row in enumerate(drape):
            v=row[k].lerp(row[k+1],f-k)
            v+=V((s*cos(f*.02575),sin(f*.02575),.2))*(bias+.062*cos(j+t*.34))
            sweep.append(v)
        fleece(sweep,random.uniform(.011,.038),tones[random.choice([0,1,2,3,4,5,8])])
    # Fine trailing underlayers.
    for j in range(7):
        f=j/6;x=s*(1.18+5.88*f);y=9.4-4.9*f
        # Follow the same curved fall as the outer fibers. Keep the centre
        # of each inner lock at least its radius inside the narrowing sheet.
        def tucked(z,radius):
            a=acos(.095+.73*f)
            u=a*122/pi;k=int(u)
            column=[row[k].lerp(row[k+1],u-k) for row in drape]
            lo=next(i for i in range(1,len(column)) if column[i].z<=z)
            v,w=column[lo-1:lo+1]
            p=v.lerp(w,(v.z-z)/(v.z-w.z))
            return p-V((s*cos(a),sin(a),0))*(radius+.57)
        path=[(x*.57,y-1.9,168.2-3*f),(x*.89,y,163),(x*1.035,y+1.31,157),
              (x*1.17,y+2.1,149),tucked(140,1.38),tucked(134,1.21),
              tucked(129,.96),tucked(124+2*f,.66),tucked(114+6*f,.21)]
        lock(path,[.65,1.25,1.45,1.66,1.38,1.21,.96,.66,.012],4,j%3+1)
    bone=hair_bind("curlL" if s>0 else "curlR")
    for j in range(4):
        k=.36*j
        path=[(s*5.46,-7.3,167.3),(s*(6.58+k),-5.42,163),(s*(6.25+k),-5.96,159),
              (s*(6.91+k),-5.9,154.58),(s*(6.22+k),-6.34,150-j*1.44),
              (s*(6.79+k),-6.34,148-j*2+s),(s*(7.73+k),-6,147-j*2+s)]
        lock(path,[.43,.48,.46,.38,.22,.13,.004],14,2+j%2)
        for i in range(8):
            f=random.uniform(-.74,.63)
            fleece([V(p)+V((f*cos(.14*i),-.48+.23*f,.06)) for i,p in enumerate(smooth(path,6))],.013,tones[random.randrange(1,8)])
bone='head'
part_color=material('Part shadow','914932')
grid(roots,part_color,False)
# Plaits follow three alternating over-under paths in a moving frame.
# Reference hairstyle: soft swept rolls with a loose fall, central fishtail
# and narrow plaits laced around it. All dimensions in cm in character space.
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
def back_y(z):
    return float(np.interp(z,[105,113,120,129,137,146,154,161,166,171],[14.1,14.83,15.22,16.2,16.44,15.21,13.75,12.97,11.83,8.7]))
for s in [-1,1]:
    bone='head'
    # Comb fine fibers along the same surface as the crown, curving down
    # into the rolled hem. There is no second sheet crossing the first.
    rows=roll_edges[s]
    for j in range(182):
        k=(j+.33)*57/182;i=int(k)
        strand=[]
        for t,(a,b) in enumerate(zip(rows[i][22:],rows[i+1][22:])):
            p=a.lerp(b,k-i)
            normal=V((p.x,p.y-1,max(0,p.z-163))).normalized()
            p+=normal*(.043+.027*sin(t*.24+j))*sin(pi*t/(len(rows[i])-23))
            strand.append(p)
        fleece(strand,random.uniform(.008,.019),tones[random.choice([1,2,2,3,3,4,5,7,8])])
    lip=rows[0][30:]
    line(lip,[.06+.27*sin(pi*i/(len(lip)-1)) for i in range(len(lip))],tones[3],10,1)
    for k in range(9):
        fleece([p+V((s*.13,.21,-.14+k*.031)) for p in lip],.016,tones[2+k%3])
    # Retain Rowan's small gold ornaments at the temples only.
    # Fit the branch and leaves to the hair above the shortened ear.
    # Cast against the swept surface only, ignoring decorative fibers.
    stride=len(rows[0])
    crown=BVHTree.FromPolygons([p for row in rows for p in row],
        [(i,i+1,i+stride+1,i+stride) for i in range((len(rows)-1)*stride)
         if i%stride<stride-1])
    def pin(y,z,offset=.135):
        hit=crown.ray_cast(V((s*20,y,z)),V((-s,0,0)))[0]
        if hit is None:raise ValueError(('Vine outside crown',s,y,z))
        return hit+V((s*offset,0,0))
    def branch(t):
        return pin(-4.57+7.85*t,166.23+.36*sin(pi*t)-.06*t)
    vine=[branch(i/36) for i in range(37)]
    line(vine,.067,gold,8,1)
    for j,t in enumerate((.06,.266,.473,.68,.885)):
        p=branch(t)
        leaf=[]
        for i in range(11):
            u=i/10
            width=.30*sin(pi*u)**.82
            y=p.y+(.63+.08*j)*u
            z=p.z+(1.08+.32*sin(j*.9))*u
            leaf.append([pin(y+k*width,z-k*width*.54,.17+.09*sin(pi*u)*(1-abs(k)))
                         for k in (-1,0,1)])
        grid(leaf,light if j%2 else gold,False,flip=s<0)
        line([r[1] for r in leaf],.025,gold,5,1)
        oval(p,(.148,.167,.173),gem,10)
    bone=hair_bind('fall')
    # Upper catenary loops start just behind the ears.
    fine_braid([(s*8.57,5.62,161.3),(s*8.41,8.41,158.18),
                (s*7.31,10.82,156.65),(s*5.67,12.79,156.27),
                (s*3.9,14.2,157.41),(s*2.24,15.22,159.81),(s*.36,15.36,162.42)],
               [.144,.171,.204,.211,.221,.239,.25],7.12)
    # A shorter free accent plait either side of the central twist.
    fine_braid([(s*.43,15.13,162.38),(s*2.15,15.16,159.31),(s*3.01,14.95,156.33),
                (s*3.56,15.45,153.11),(s*3.39,15.76,150.25),(s*3.08,16.42,147.44)],
               [.181,.19,.176,.137,.105,.046],7.8)
# Fishtail: diagonal sections fold over a tapered core, alternating at center.
bone=hair_bind('plait')
def braidwidth(z):
    return float(np.interp(z,[109,112,121,129,141,151,158,161,163],[.18,.58,.91,1.24,1.78,2.21,2.4,1.62,.61]))
def center_x(z):return .34*sin((z-162)*.19)
def crest(z):return back_y(z)+1.02+braidwidth(z)*.68
zs=np.linspace(163,111,86)
line([(center_x(z),back_y(z)+.69,z) for z in zs],[braidwidth(z)*.93 for z in zs],tones[1],18,1,.76)
for j in range(80):
    s=1 if j%2 else -1
    z=162-j*.618+.19*sin(.51*j)+random.uniform(-.069,.069)
    w=braidwidth(z)*random.uniform(.94,1.07);x=center_x(z)+.05*sin(j)
    path=[(x+s*w*.43,back_y(z)+.75,z+.29*w),
          (x+s*w*.89,crest(z)-.48*w,z-.12*w),
          (x+s*w*.61,crest(z)+.012*w,z-.65*w),
          (x+s*w*.08,crest(z)+.038*w,z-.91*w),
          (x-s*w*.39,crest(z)-.23*w,z-1.28*w)]
    line(path,[.12,.69,.74,.64,.11],random.choice(tones[2:5]),12,4,.73)
    for k in range(6):
        strand=[]
        for i,p in enumerate(smooth(path,4)):
            strand.append(V(p)+V((0,.46*sin(pi*i/16)**.54,.115*(k-2.5)+.027*sin(i+k))))
        fleece(strand,.013,tones[random.choice([1,2,3,4,4,5])])
# Two narrow braids cross and open out into a second loop, held by the twist.
for s in [-1,1]:
    def lace(x,z,h):return (center_x(z)+x*s,crest(z)+h,z)
    fine_braid([(s*8.61,6.41,161.1),(s*8.54,10.75,154.45),(s*7.4,13.76,150.15),
            (s*5.46,15.86,147.21),lace(2.31,144.8,-.11),lace(0,143.02,1+.23*s),
            lace(-2.66,140.57,.15),lace(-3.23,136.74,-.54),lace(-2.55,132.88,-.16),
            lace(0,129.54,.88-.24*s),lace(1.94,126.34,.03),lace(1.44,122.67,-.14),
            lace(0,119.38,.8+.19*s),lace(-.82,116.68,.24),lace(0,112.49,.59)],
            [.15,.176,.178,.185,.2,.215,.192,.177,.183,.181,.164,.147,.136,.11,.066],24)
    # Twisted half-up knot.
    lock([(s*4.25,13.34,160.12),(s*2.35,14.38,161.07),(s*.81,14.88,162.44),(0,14.62,163.58)],
         [.33,.64,.67,.16],7,3)
line([(center_x(112),15.87,112.54),(center_x(112),15.87,111.68)],.77,leather,14)
for i in range(6):
    k=(i-2.5)*.22
    lock([(k*.51,15.88,111.79),(k*1.14,15.77,110.26),(k*1.29+.22,15.39,108.31),(k+.8,15.12,106.33+i*.33)],
        [.19,.39,.24,.005],4,i%4+1)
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
    # Short curved hairs soften the lower temple and join the swept roots.
    for j in range(42):
        t=rng_side.uniform(.02,.93)
        y=-5.48+2.64*t
        z=159.72+1.37*t+rng_side.uniform(-.43,.37)
        pts=[]
        for i in range(14):
            f=i/13
            yy=y+1.27*f*f-.19*sin(f*pi)
            zz=z+2.71*f
            hit=bvh.ray_cast(V((s*20,yy,zz)),V((-s,0,0)))[0]
            if not hit or abs(hit.x)>7.69:break
            pts.append(hit+V((s*(.024+.13*sin(pi*f)),0,0)))
        if len(pts)>4:fleece(pts,rng_side.uniform(.008,.018),tones[rng_side.randrange(1,5)])
    # Close the exposed wedge behind the ear with a narrow fan that
    # grows from the mastoid and blends into the hair over the collar.
    def behind_ear(u):
        path=[(6.39, .58+2.3*u,162.7),(7.28+.6*u,.68+3.1*u,160.4),
              (7.49+.72*u,.71+3.76*u,158.2),(7.15+1.05*u,1.09+4.32*u,156.4),
              (6.69+1.72*u,1.7+4.66*u,154.7),(6.66+1.93*u,2.71+4.96*u,151.8),
              (7.35+1.35*u,4.45+4.65*u,148),(8.49+.77*u,7.98+2.13*u,142)]
        return [V((s*x,y,z)) for x,y,z in smooth(path,5)]
    patch=[behind_ear(j/24) for j in range(25)]
    grid(patch,tones[2],False,flip=s<0,across=True)
    for j in range(76):
        u=(j+rng_side.random())/76
        strand=behind_ear(u)
        for i,p in enumerate(strand):
            p.x+=s*(.039+.034*sin(19*u+i*.22))*sin(pi*i/35)
        fleece(strand,rng_side.uniform(.009,.022),tones[rng_side.choice([1,2,2,3,4,7])])
# The underlayer starts inside the occiput and continues behind the collar.
# The rolled side pieces and their ornaments retain their original paths.
nape_rng=random.Random(116)
bone=hair_bind('fall')
for s in (-1,1):
    for j in range(13):
        a=(j+.25)*pi/25
        lateral=sin(a); rear=cos(a)
        dx=nape_rng.uniform(-.36,.36)
        path=[(s*(4.25*lateral),2.7+2*rear,160.5),
              (s*(5.54*lateral),3.04+3.16*rear,157.2),
              (s*(6.66*lateral),3.65+3.96*rear,153.1+1.7*lateral),
              (s*(7.36*lateral+dx),4.66+4.25*rear,149.4),
              (s*(8.4*lateral+dx),6.87+4.26*rear,144.1),
              (s*(9.5*lateral),9.27+3.55*rear,137.5),
              (s*(9.9*lateral+dx),11.25+2.5*rear,127+nape_rng.uniform(-3,3))]
        lock(path,[.56,1.27,1.43,1.65,1.47,1.12,.08],7,nape_rng.choice([1,2,2,3,7]))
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
knit=material('Pine merino','243A34',0,.83)
stitch=material('Moss binding','384842',0,.7)
hide=material('Waxed chestnut','3F2622',0,.49)
pants=material('Smoked walnut','44312D',0,.56)
rib=material('Oiled leather','513632',0,.46)
edge=material('Cut edge','281A1C',0,.66)
plate=material('Orange cuir bouilli','C85013',0,.46)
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
loft([(103,0,0,14.4,10.55),(110,0,0,12.6,9.45),(116,0,0,11.9,8.78),(126,0,-.3,14.4,10.3),(133,0,-.8,15,10.55),(138,0,0,16.9,9.1),(141,0,0,17.4,8.32),(144,0,0,12,6.76),(146,0,0,6,5.96),(149,0,0,5.38,5.75),(151,0,0,5.31,5.57)],knit,52,4)
# A thin turned edge on the continuous knit, with texture supplied by the wool map.
loft([(145,0,0,6.5,6.24),(146,0,0,6.22,6.1),(148,0,0,5.85,5.94),(150.5,0,0,5.57,5.78),(150.86,0,0,5.6,5.81),(151,0,0,5.45,5.69)],knit,56,3)
# Hard molded leather, broad curved cups with a continuous bridge.
shape=smooth([(108,14.7,11.57),(113,13.46,10.54),(118,13.65,10.6),(123,14.9,11.36),(127,16.06,11.96),(132,16.5,12.61),(136,16.08,11.9),(140,15.7,10.63),(144,14,8.2)],9)
def shell(a,z,off=0):
    w,d=[float(np.interp(z,sz,v)) for v in (sw,sd)]
    x=w*sin(a)
    bulge=4.21*bell(abs(x)-7.23,5.95)*bell(z-130.72,5.19)*max(0,cos(a))**.6
    return V(((w+off)*sin(a),-(d+off)*cos(a)-bulge,z))
sz,sw,sd=np.array(shape).T
def rim(a,t,off=0):
    low=109.6+2.72*sin(a)**2
    high=138.4+3.37*bell(abs(sin(a))-.67,.255)-3.6*abs(sin(a))**7
    return shell(a,low*(1-t)+high*t,off)
grid([[rim(a,i/54) for a in angles(124)] for i in range(55)],plate)
for t,r,col in [(0,.47,burnish),(.024,.123,brass),(.943,.113,carve),(.981,.16,brass),(1,.46,burnish)]:
    line([rim(a,t,.11) for a in angles(168)+[tau]],r,col,8,1)
for a in angles(124):
    line([rim(a,.913,.16),rim(a+.029,.913,.16)],.053,thread,5,1)
for s in [-1,1]:
    # Riveted side joins. Shoulder straps are fitted after remeshing.
    for a in [1.06,1.22,2.03]:
        line([rim(s*a,t,.13) for t in np.linspace(.025,.954,27)],.17,carve,6,1)
    for t in (.14,.44,.71,.859):
        oval(rim(s*1.14,t,.24),(.33,.33,.33),brass,10)
    for t in (.21,.44,.68):
        line([rim(s*a,t,.47) for a in np.linspace(1.24,1.97,11)],1.09,hide,10,1,.38)
# Tracing in x,z lets the branches wrap around both curves of the breastplate.
def at(x,z,pad=.18):
    return shell(asin(max(-.99,min(.99,x/np.interp(z,sz,sw)))),z,pad)
def tool(path,widths,col,offset=.18):
    pts=smooth([(x,z,r) for (x,z),r in zip(path,widths)],5)
    line([at(x,z,offset) for x,z,r in pts],[r for x,z,r in pts],col,7,1)
def oak(path,w):
    widths=[w*(1-.93*i/(len(path)-1)) for i in range(len(path))]
    tool(path,[v*1.43+.04 for v in widths],carve,.135)
    tool(path,[v*.58 for v in widths],brass,.196+w*.92)
def leaflet(x,z,dx,dz,w):
    n=hypot(dx,dz);rows=[]
    for t in np.linspace(0,1,10):
        r=w*sin(t*pi)**.83
        rows.append([at(x+t*dx+v*dz*r/n,z+t*dz-v*dx*r/n,.19+.21*(1-abs(v))*sin(t*pi)) for v in (-1,0,1)])
    grid(rows,brass,False)
for s in [-1,1]:
    def limb(points,w):oak([(s*x,z) for x,z in points],w)
    limb([(1.33,113.4),(.4,117),(.49,121.3),(2.24,125.4),(5.63,128.22),(6.74,132.23),(10.1,135.11),(11.9,137.81)],.54)
    limb([(.48,120.73),(3.63,123.47),(7.9,124.02),(10.34,126.25),(12.5,126.12)],.28)
    limb([(4.42,127.54),(7.13,127.76),(9.64,130.68),(12.76,131.3)],.25)
    limb([(1.8,124.47),(1.88,128.51),(3.55,131.64),(3.45,134.22),(5.14,136.48)],.26)
    limb([(7.03,132.91),(6.33,135.06),(7.54,137.31)],.16)
    limb([(1.03,116.45),(3.78,114.54),(8.22,114.58),(10.27,113.34)],.37)
    limb([(.48,117.6),(3.71,117.16),(7.85,119.26),(10.27,119.42)],.25)
    limb([(.87,115.43),(2.13,113.31),(5.52,111.7)],.27)
    for x,z,dx,dz in [(3.24,132.12,2,.91),(3.5,134,-1.3,1.52),(6.8,131.89,1.54,.79),(6.58,129.81,-1.21,1.64),(9.67,130.8,.61,1.92),(10.62,131.05,1.83,1.27),(8.77,134.1,.06,1.49),(10.43,135.42,1.87,.14),(6.97,136.32,-1.23,1.25),(4.8,123.81,1.46,1.77),(8.65,124.64,1.97,-.2),(3.43,117.03,1.32,1.46),(7.02,118.99,1.29,1.56),(8.18,114.51,1.48,1.67)]:
        leaflet(x*s,z,dx*s,dz,.418)
for r,c in [(1.71,carve),(1.46,brass)]:
    line([at(r*sin(a),133.86+r*cos(a),.16) for a in angles(32)+[tau]],.16,c,7,1)
oval(at(0,133.86,.26),(1.12,.39,1.12),gem,20)
for z,r in [(127,.3),(128.4,.21),(129.59,.14),(137,.25)]:
    oval(at(0,z,.24),(r,r,r),light,10)
# Trousers, belt and thigh harness
bone='root'
loft([(81.9,0,0,4.75,5.3),(87,0,.58,13.83,10.73),(92,0,1.03,18.71,12.76),(97,0,.88,18.48,12.47),(102,0,0,16.6,11.55),(109,0,0,14.26,10.9),(112,0,0,13,10.25)],pants,54,4)
# A thin closed leather cross-section with rolled edges. The top of the
# belt follows the waist and the lower edge flares slightly over the hips.
def strap_section(w):
    return [(-w,-.12),(-w,-.04),(-w+.055,.024),(-w+.13,.045),
            (-w+.23,.01),(-w+.32,.018),(0,.043),(w-.32,.018),
            (w-.23,.01),(w-.13,.045),(w-.055,.024),(w,-.04),
            (w,-.12),(w-.09,-.19),(0,-.19),(-w+.09,-.19)]
def belt(a,h,offset=0):
    z=104+h-.38*cos(a)+.16*sin(a)
    return V(((16.48-.34*(z-104)+offset)*sin(a),
              -(11.83-.115*(z-104)+offset)*cos(a),z))
def finished_edge(i,j):
    return hide if 2<=j<=9 else edge
grid([[belt(a,h,r) for h,r in strap_section(2.13)] for a in angles(144)+[tau]],finished_edge,flip=True)
for k in [-1,1]:
    for a in angles(140):
        if cos(a)>.97:continue
        line([belt(t,k*1.78,.053) for t in (a,a+.026)],.039,thread,5,1)
# Rounded rectangular brass frame with a roller, pin and punched holes.
frame=[]
for i in range(4):
    for t in np.linspace(i*pi/2,(i+1)*pi/2,8):
        frame.append(((2.24 if i in (0,3) else -2.24)+.49*cos(t),-12.24,
                      103.62+(1.51 if i<2 else -1.51)+.49*sin(t)))
line(frame+[frame[0]],.197,brass,10,1,.77)
line([(-2.73,-12.24,102.34),(-2.73,-12.24,104.90)],.25,brass,12,1)
line([(2.72,-12.32,103.62),(1.8,-12.45,103.62),(.07,-12.17,103.62),(0,-11.92,103.62)],.122,brass,9,3)
for a in [0,-.096,-.24,-.41,-.505]:
    oval(belt(a,0,.065),(.125,.047,.125),edge,10,(0,0,a))
for s in [-1,1]:
    # The previous side finishes on the hand. Bind every keeper and its
    # stitches rigidly to the belt before switching back to limb weights.
    bone='root'
    for a in [.32,.95,1.62,2.38]:
        def keeper(h,u,d):
            return belt(s*a+u/15,h,.39+d-.27*min(1,max(0,abs(h)-2.12)*2.7))
        grid([[keeper(h,u,d) for u,d in strap_section(.57)]
              for h in np.linspace(-2.48,2.48,21)],hide,cap=True,flip=True)
        for h in (-1.87,1.87):
            line([keeper(h,u,.07) for u in (-.32,.32)],.045,thread,5,1)
    def legs(p):
        if p[2]>83:return blend('thigh'+str(s),'root',(p[2]-83)/12)
        if p[2]>30:return blend('shin'+str(s),'thigh'+str(s),(p[2]-42)/10)
        return blend('foot'+str(s),'shin'+str(s),(p[2]-6)/7)
    bone=legs
    x=s*10.3
    leg=[(29,x,0,5.46,6.55),(38,x,0,5.76,6.53),(45,x,-.69,5.87,6.32),(49,x,-.62,5.96,6.88),(54,x,-.43,6.43,7.44),(59,s*10,.04,6.91,8.25),(67,s*9.64,0,7.94,9.52),(75,s*9.22,0,8.95,10.66),(83,s*8.91,.14,9.68,11.38),(89,s*8.77,.92,10.16,11.67),(94,s*8.4,1,9.78,10.42),(98,s*7.9,1,7.26,8.3)]
    loft(leg,pants,44,4)
    courses=np.array(smooth(leg,5)).T
    def seam(z,a,extra=.09):
        xx,y,w,d=[np.interp(z,courses[0],v) for v in courses[1:]]
        return V((xx+s*(w+extra)*sin(a),y-(d+extra)*cos(a),z))
    for a in (1.17,1.29,-1.22):
        line([seam(z,a) for z in range(35,92)],.105,rib,6,1)
    for z in np.arange(57.5,89,.72):
        line([seam(z,1.23,.126),seam(z+.43,1.23,.126)],.045,thread,4,1)
    # Individual arched knee bellows over a reinforced inset.
    for k in range(10):
        z=41.5+1.47*k
        line([seam(z+1.48*cos(a*1.42),a,.17) for a in np.linspace(-1.14,1.14,24)],.649,rib,10,1,.7)
    for k in [40.37,55.96]:
        line([seam(k+1.48*cos(a*1.42),a,.14) for a in np.linspace(-1.14,1.14,24)],.18,leather,7,1)
    if s==1:
        for z in [66,81.5]:
            grid([[seam(z+i+1.31*sin(a),a,.46) for a in angles(48)] for i in (-1.59,0,1.59)],hide)
            for j in [-1.46,1.46]:line([seam(z+j+1.31*sin(a),a,.53) for a in angles(48)+[tau]],.136,leather,6,1)
            for i in (-.8,.8):oval(seam(z,.21+i*.075,.68),(.29,.21,.29),brass,10)
        # Closed scabbard, brass chape, swept guard and leather-bound hilt.
        def sheath(z):return V((17.1+(z-73)*.095,-7.35-.063*(z-73),z))
        line([sheath(z) for z in (56,58,65,79,84)],[.27,1.53,2.21,2.71,2.86],hide,16,3,.62)
        for z,r,h in [(56.68,.96,1.68),(58.4,1.69,.72),(81.7,2.89,.55),(83.24,3.04,1.41)]:
            line([sheath(z),sheath(z+h)],r,brass,20,1,.68)
        for k in [-1,1]:
            line([sheath(z)+V((k*w*.68,-w*.49,0)) for z,w in [(58,1.63),(65,2.33),(79,2.84),(83,2.89)]],.107,thread,6)
        line([sheath(84.47)+V((dx,-.18,z)) for dx,z in [(-5.39,.87),(-4.32,.83),(0,0),(4.15,.23),(5.32,1.48)]],[.34,.66,.88,.65,.22],brass,12)
        line([sheath(z) for z in (85,87,93,96)],[1.53,1.34,1.22,1.41],leather,16)
        for z in range(86,96):
            line([sheath(z)+V((1.35*sin(a),-1.35*cos(a),.38*sin(a))) for a in angles(18)+[tau]],.14,edge,5,1)
        oval(sheath(96.65),(1.81,1.57,1.61),brass)
        oval(sheath(96.65)+V((0,-1.41,0)),(.89,.49,.98),green)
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
    # Both hands at rest, thumbs angled toward the front of the thighs.
    shoulder=V((s*16.52,0,138.55-.35*s))
    elbow=V((s*21.73,1.4+s,109.5-.46*s))
    wrist=V((s*(24.18 if s>0 else 22.55),-5.37+2.24*s,84.65-.43*s))
    fwd=V((-.115*s,-.19,-1)).normalized()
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
    for t,r in [(.89,3.31),(.96,3.21)]:
        line([along(t),along(t+.027)],r,stitch,24,1)
    # Turned merino cuffs with ribbed hems and a flatlock sleeve seam.
    for i in range(34):
        a=tau*i/34
        line([along(t)+V((sin(a)*r,-cos(a)*r,0)) for t,r in
              [(.89,3.26),(.931,3.2),(.964,3.12)]],.061,stitch,5,1)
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
    return p+normal*height

# Unite the fitted torso, arms and legs before adding clothing ease.
# This is a hidden tailoring mannequin in the source file, never rendered.
def fitting_form():
    panels=[f for f,m in zip(faces,mids) if m in (knit,pants)]
    ids={v:i for i,v in enumerate(sorted({v for f in panels for v in f}))}
    geo=bpy.data.meshes.new('Continuous fitting form')
    geo.from_pydata([verts[i] for i in ids],[],[[ids[v] for v in f] for f in panels])
    mannequin=bpy.data.objects.new('00 • Body fitting form',geo)
    sc.collection.objects.link(mannequin)
    bpy.context.view_layer.objects.active=mannequin
    mannequin.select_set(True)
    geo.remesh_voxel_size=.005
    bpy.ops.object.voxel_remesh()
    relax=mannequin.modifiers.new('Anatomical transitions','SMOOTH')
    relax.factor=.83;relax.iterations=21
    bpy.ops.object.modifier_apply(modifier=relax.name)
    normals=[v.normal.copy() for v in mannequin.data.vertices]
    for v,normal in zip(mannequin.data.vertices,normals):
        x,y,z=v.co*100
        if z<103:v.co=V(shape_trousers(x,y,z))*.01
        elif y<0 and abs(x)<14:v.co.y-=.035*bell(abs(x)-6.9,5.8)*bell(z-130,5.7)
        v.co-=normal*.004
    mannequin.data.update()
    mannequin.select_set(False)
    mannequin.hide_render=True
    mannequin.hide_set(True)
    return mannequin
mannequin=fitting_form()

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
            return blend('thigh'+sign,'root',max((z-78)/16,1-abs(x)/5))
        if abs(x)<14 or (abs(x)<18 and z<124):return body(p)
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
weld_garment(pants,.42)
weld_garment(knit,.37)
# Sample a fan of rays around each shoulder. Both the stitched edges and
# the central leather panel follow the same fitted surface over the rim.
contact=[f for f,m in zip(faces,mids) if m in (knit,plate,burnish) and verts[f[0]][2]>1.29]
lookup={i:k for k,i in enumerate(sorted({v for f in contact for v in f}))}
support=BVHTree.FromPolygons([V(verts[i])*100 for i in lookup],
                            [[lookup[i] for i in f] for f in contact])
bone='chest'
for s in (-1,1):
    def strap_ray(t,u):
        a=.14+(pi-.28)*t
        x=9.86+1.91*sin(pi*t)+u
        return V((s*x,0,135.8)),V((0,-cos(a),sin(a)))
    distances=np.zeros((81,15))
    for i in range(81):
        for j in range(15):
            center,direction=strap_ray(i/80,(j-7)*.25)
            hit=support.ray_cast(center+direction*20,-direction,20)[0]
            if hit is None:raise ValueError(('Missing shoulder surface',s,i,j))
            distances[i,j]=(hit-center).length
    # Leather bridges small folds but never dips through the rolled rim.
    fitted=distances.copy()
    for _ in range(38):
        d=np.pad(fitted,1,mode='edge')
        fitted=np.maximum(distances,(d[:-2,1:-1]+d[2:,1:-1]+d[1:-1,:-2]+d[1:-1,2:])*.25)
    def strap(t,u,h=0):
        v=min(80,max(0,t*80)); i=min(79,int(v))
        w=min(14,max(0,u*4+7)); j=min(13,int(w))
        radius=sum((fitted[k,j]*(1-(w-j))+fitted[k,j+1]*(w-j))*f
                   for k,f in [(i,1-(v-i)),(i+1,v-i)])
        center,direction=strap_ray(t,u)
        return center+direction*(radius+.235+h)
    grid([[strap(i/80,u,d) for u,d in strap_section(1.59)] for i in range(81)],
         finished_edge,cap=True,flip=s<0)
    for k in (-1,1):
        for i in range(43):
            t=.017+i*.0225
            line([strap(t,k*1.23,.058),strap(t+.013,k*1.23,.058)],.043,thread,5,1)
    for t in (.046,.954):
        for u in (-.67,.67):
            oval(strap(t,u,.055),(.226,.126,.226),brass,12)
            oval(strap(t,u,.167),(.078,.037,.078),carve,8)
# Assemble a single smooth skinned mesh and a reusable skeleton.
mesh=bpy.data.meshes.new('Rowan')
mesh.from_pydata(verts,[],faces);mesh.update()
ob=bpy.data.objects.new('Rowan • Keeper of the paths',mesh);sc.collection.objects.link(ob)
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
rig=bpy.data.armatures.new('Feyrin')
actor=bpy.data.objects.new('Rowan',rig);sc.collection.objects.link(actor)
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
# Layer masks are editable in Blender and do not increase the skin palette.
for name,materials in [('01 • Merino',[knit,stitch]),('02 • Breeches',[pants,rib]),
                       ('03 • Cuirass',[plate,burnish,carve]),('04 • Hair',tones)]:
    ids=set(i for f,m in zip(faces,mids) if m in materials for i in f)
    ob.vertex_groups.new(name=name).add(list(ids),1,'REPLACE')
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
    # Contrapposto with counter-rotation and a small drop between footfalls.
    delta=V((3.51*lead+.44,.52*sin(t-.1),-.95+.31*lead**2))
    pelvis=(.44*sin(2*t),-2.29*lead,2.9*lead)
    rootq=Euler(tuple(radians(a) for a in pelvis)).to_quaternion()
    pose('root',pelvis,delta)
    pose('chest',(.96*breath,4.48*lag,-4.6*lag+1.12*sin(t-.39)),(-.27*lead,0,.32*breath))
    pose('head',gesture(t))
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
actor.animation_data.action.name='Autumn vigil'
sc.frame_set(0)
print('Rowan',len(verts),'vertices',len(faces),'faces',flush=True)
if '--draft' not in sys.argv: bpy.ops.export_scene.gltf(filepath=str(out/'rowan_real.glb'),export_format='GLB',use_visible=True,export_animations=True,export_frame_range=True,export_animation_mode='ACTIVE_ACTIONS',export_force_sampling=True,export_yup=True)
# Blender 4.3 exports a bump height image as a tangent normal map and
# drops the multiply node's tint. Encode the glTF equivalents explicitly.
def pack_fibers(path):
    import struct,json
    raw=path.read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size])
    for mat in doc['materials']:
        name=mat.get('name','')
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
if '--draft' not in sys.argv:pack_fibers(out/'rowan_real.glb')
import base64
page=(root/'tools/rowan-real-preview.html').read_text(encoding='utf-8-sig')
page=page.replace('EVANGELINE_SKETCH_PNG',base64.b64encode((root/'game/interface/dialogue/evangeline-sketch.png').read_bytes()).decode())
page=page.replace('ROWAN_SKETCH_PNG',base64.b64encode((root/'game/interface/dialogue/rowan-sketch.png').read_bytes()).decode())
if '--draft' not in sys.argv: (art/'Rowan-Real.html').write_text(page.replace('ROWAN_MODEL',base64.b64encode((out/'rowan_real.glb').read_bytes()).decode()),encoding='utf-8')
# Studio lighting for the source file and preview renders only.
sc.world=bpy.data.worlds.new('Dusk');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.102,.117,.122,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.68
def aim(obj,target):obj.rotation_euler=(V(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def softbox(p,power,size,color):
    bpy.ops.object.light_add(type='AREA',location=p)
    l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.data.color=color;aim(l,(0,0,1.18))
softbox((-2,-3,3.5),178,2.24,(1,.81,.64))
softbox((2.5,-2,2.1),62,2.1,(.63,.79,1))
softbox((.5,1.4,2.5),133,1.55,(1,.53,.21))
bpy.ops.object.camera_add()
cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=2;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
def camera(close=False):
    cam.location=(1.15 if close else .33,-4,1.57 if close else 1.09)
    aim(cam,(0,0,1.535) if close else (0,0,.913))
    cam.data.ortho_scale= .522 if close else 1.94
    sc.render.resolution_x,sc.render.resolution_y=(732,732) if close else (690,1024)
camera()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(art/'Rowan-Real.blend'))
if '--profiles' in sys.argv:
    sc.cycles.samples=2
    sc.render.resolution_x=sc.render.resolution_y=540
    cam.data.ortho_scale=.307
    for side in [-1,1]:
        sc.frame_set(62 if side<0 else 242)
        cam.location=(side*4,-.42,1.63)
        aim(cam,(0,0,1.626))
        sc.render.filepath=str(Path(os.environ['TEMP'])/('rowan-temple%d.png'%side))
        bpy.ops.render.render(write_still=True)
    sc.frame_set(0)
    sc.cycles.samples=3
# The rear plate is the primary check for the half-up arrangement.
cam.location=(0,4.6,1.49)
aim(cam,(0,.1,1.414));cam.data.ortho_scale=.748
sc.render.resolution_x,sc.render.resolution_y=632,900
sc.render.filepath=str(art/'Rowan-Real-hair.png')
bpy.ops.render.render(write_still=True)
for close in (False,True):
    sc.frame_set(0 if close else 45)
    camera(close);sc.render.filepath=str(art/('Rowan-Real-face.png' if close else 'Rowan-Real.png'))
    bpy.ops.render.render(write_still=True)
