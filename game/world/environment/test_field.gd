extends Node3D
## Disposable geometry outside imported content. The central lane is obstacle-free.


func _ready() -> void:
	_box(Vector3(0, -0.12, -10), Vector3(46, 0.2, 54), Color("61794d"))
	_box(Vector3(0, -0.05, -10), Vector3(3.6, 0.1, 42), Color("bba277"))
	for side in [-1, 1]:
		for index in 15:
			var x := float(side) * (11.0 + (index * 3) % 7)
			var base := Vector3(x, 0, 5.0 - index * 2.3)
			_box(base + Vector3.UP, Vector3(0.6, 2, 0.6), Color("59402e"))
			var crown := CylinderMesh.new()
			crown.bottom_radius = 2.3
			crown.top_radius = 0.0
			crown.height = 5.0 + index % 4
			crown.radial_segments = 7
			_place(crown, base + Vector3.UP * (1.2 + crown.height * 0.5), Color("214d42"))
		_box(Vector3(side * 2.2, 2, -20), Vector3(0.8, 4, 0.8), Color("59402e"))
	_box(Vector3(0, 4, -20), Vector3(5.6, 0.8, 1.0), Color("733e32"))


func _box(at: Vector3, dimensions: Vector3, color: Color) -> void:
	var box := BoxMesh.new()
	box.size = dimensions
	_place(box, at, color)


func _place(mesh: PrimitiveMesh, at: Vector3, color: Color) -> void:
	var model := MeshInstance3D.new()
	var surface := StandardMaterial3D.new()
	surface.albedo_color = color
	mesh.material = surface
	model.mesh = mesh
	model.position = at
	add_child(model)
