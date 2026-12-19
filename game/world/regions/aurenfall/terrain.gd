extends Node3D
## The source map samples one metre per pixel, with north along -Z.
const WIDTH = 719
var vertices: PackedVector3Array
var land := PackedByteArray()
var forest := Node3D.new()
var inn := Node3D.new()
var cage := Node3D.new()
var fire := Node3D.new()
var wolf := Node3D.new()
var tear := Node3D.new()
var bed := Node3D.new()

func _ready():
	var arrays = $Terrain.multimesh.mesh.surface_get_arrays(0)
	vertices = arrays[Mesh.ARRAY_VERTEX]
	land.resize(WIDTH*631)
	var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	for i in range(0,idx.size(),3):
		var k := idx[i+2]
		if k < land.size() and idx[i+1] == k+WIDTH:
			land[k] = 1
	for n in [forest,inn,cage,fire,wolf,tear,bed]:
		add_child(n)
	_build_forest()
	_build_inn()
	_build_wolf()
	for i in 7:
		var log_piece = box(fire,Vector3.ZERO,Vector3(.15,.16,1.3),"56372c")
		log_piece.rotation.y = i*PI/7
	flame(fire,Vector3(0,.28,0))
	box(bed,Vector3.ZERO,Vector3(.95,.13,2),"3c5855")
	box(bed,Vector3(0,.11,-.74),Vector3(.88,.17,.4),"d7b788")

func on_land(p: Vector2) -> bool:
	if forest.visible and Rect2(756,393,26,34).has_point(p):
		return true
	return Rect2(540,0,718,630).has_point(p) and land[floori(p.x)-540+WIDTH*floori(p.y)] == 1

func ground(p: Vector2) -> float:
	if p.y >= 398 and absf(p.x-769)<14 and p.y < 428:
		return 15.6
	var i = clampi(floori(p.x)-540+WIDTH*floori(p.y),0,WIDTH*630-2)
	var u = p.x-floor(p.x)
	var v = p.y-floor(p.y)
	var h: float
	if u+v<=1:
		h = vertices[i].y*(1-u-v)+vertices[i+1].y*u+vertices[i+WIDTH].y*v
	else:
		h = vertices[i+WIDTH+1].y*(u+v-1)+vertices[i+1].y*(1-v)+vertices[i+WIDTH].y*(1-u)
	for bridge in [Vector3(859,368,.08),Vector3(953,590,.53)]:
		var local := (p-Vector2(bridge.x,bridge.y)).rotated(bridge.z)
		if absf(local.x)<16.5 and absf(local.y)<5:
			h = maxf(h,5.08-1.6*pow(local.x/16,2))
	return maxf(h,-.55)

func at(p: Vector2) -> Vector3:
	return Vector3(p.x,ground(p),p.y)

func box(parent, pos: Vector3, size: Vector3, tint: String, glow=false):
	var b := MeshInstance3D.new()
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(tint)
	if glow:
		m.emission_enabled = true
		m.emission = Color(tint)
		m.emission_energy_multiplier = 2
	b.mesh = BoxMesh.new()
	b.mesh.size = size
	b.mesh.material = m
	parent.add_child(b)
	b.position = pos
	return b

func flame(parent, pos):
	var light := OmniLight3D.new()
	parent.add_child(light)
	light.position = pos+Vector3.UP
	light.light_color = Color("ff9d45")
	light.light_energy = 5
	light.omni_range = 6
	for i in 5:
		box(parent,pos+Vector3(.12*(i-2),.04*(i%2),0),Vector3(.13,.5+.21*(i%3),.24),"ff9229" if i%2 else "ffd25f",true).rotation.z = .2*(i-2)

func _build_inn():
	inn.position = Vector3(913,100,479)
	box(inn,Vector3(0,-.1,0),Vector3(8,.2,8),"75432e")
	for signum in [-1,1]:
		box(inn,Vector3(0,2,4*signum),Vector3(8,4,.2),"8b6551")
		box(inn,Vector3(4*signum,2,0),Vector3(.2,4,8),"98765d")
		for x in [-3,0,3]:
			box(inn,Vector3(x,2,3.8*signum),Vector3(.2,4,.2),"41291d")
	box(inn,Vector3(0,4,0),Vector3(8,.3,8),"513525")
	box(inn,Vector3(2,.3,2),Vector3(2,.6,3),"482d23")
	box(inn,Vector3(2,.7,2),Vector3(2,.2,3),"87524b")
	box(inn,Vector3(-1,.08,-2),Vector3(1,.16,.6),"ffdbaf")
	box(inn,Vector3(-1,1.9,-3.6),Vector3(2.6,3.8,.7),"504339")
	box(inn,Vector3(-1,.7,-3.2),Vector3(1.6,1.4,.3),"211917")
	flame(inn,Vector3(-1,.5,-2.9))

func _build_forest():
	forest.position = Vector3(769,15.6,398)
	box(forest,Vector3(0,-1,15),Vector3(38,2,32),"332a28")
	var rng := RandomNumberGenerator.new()
	rng.seed = 4728
	for i in 56:
		var p := Vector3(rng.randf_range(3,16)*(-1 if i%2 else 1),0,rng.randf_range(2,30))
		var h := rng.randf_range(6,16)
		box(forest,p+Vector3.UP*h*.5,Vector3(.7,h,.68),"251f22").rotation.z = rng.randf_range(-.16,.16)
		for j in 4:
			box(forest,p+Vector3(0,h*.38+j,0),Vector3(.26,5,.25),"211d20").rotation = Vector3(.35*j,1.1*i,.72 if j%2 else -.7)
	tear.position = forest.position
	for side in [-1,1]:
		for i in 10:
			box(tear,Vector3(side*(.4+sin(i*.32)*.8),i*.36,0),Vector3(.055,.42,.06),"b9a3ff",true).rotation.z = -.52*side*cos(i*.32)
	cage.position = Vector3(769,16.75,416)
	box(cage,Vector3(1.8,2.55,0),Vector3(4.4,.26,.29),"302425")
	box(cage,Vector3(0,1.44,0),Vector3(.05,2.15,.05),"927950")
	for i in 10:
		box(cage,Vector3(.37*cos(TAU*i/10),0,.37*sin(TAU*i/10)),Vector3(.024,.85,.024),"a67cc3")
	for side in [-1,1]:
		box(cage,Vector3(0,.44*side,0),Vector3(.82,.06,.82),"7952a6",true)

func _build_wolf():
	box(wolf,Vector3(0,.97,0),Vector3(.75,.82,1.86),"14131e")
	box(wolf,Vector3(0,1.48,-.88),Vector3(.68,.7,.74),"201c2b")
	box(wolf,Vector3(0,1.32,-1.39),Vector3(.44,.27,.46),"0f0d15")
	for s in [-1,1]:
		box(wolf,Vector3(s*.24,1.94,-.8),Vector3(.17,.4,.23),"161322").rotation.z = s*.3
		box(wolf,Vector3(s*.19,1.57,-1.26),Vector3(.11,.07,.06),"f37a24",true)
		for t in [-1,1]:
			box(wolf,Vector3(s*.27,.47,t*.68),Vector3(.22,.95,.25),"161322")
