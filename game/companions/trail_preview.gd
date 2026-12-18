extends Node3D
## Capped sparkles along a straight, unobstructed test lane.
## Replace the straight segment with samples from the route planner on real terrain.
const COUNT := 20
var sparkles: Array[MeshInstance3D] = []


func _ready() -> void:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = Color(0.84, 0.49, 1.0)
	var mesh := SphereMesh.new()
	mesh.material = material
	mesh.radius = 0.055
	mesh.height = 0.11
	mesh.radial_segments = 8
	mesh.rings = 4
	for i in COUNT:
		var mote := MeshInstance3D.new()
		mote.mesh = mesh
		add_child(mote)
		sparkles.append(mote)


func draw_segment(start: Vector3, goal: Vector3, seconds: float) -> void:
	for i in COUNT:
		var t := fmod(float(i) / COUNT + seconds * 0.32, 1.0)
		var point := start.lerp(goal, t)
		point.y += 0.09 * sin(seconds * 5.0 + i)
		sparkles[i].global_position = point
		sparkles[i].scale = Vector3.ONE * (0.08 + sin(t * PI))
