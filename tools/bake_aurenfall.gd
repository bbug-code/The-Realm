extends SceneTree
## Run after tools/aurenfall.cjs and Godot --import from the project.
const BASE = "res://world/regions/aurenfall/"
var bin: FileAccess

func read_bytes(span: Array) -> PackedByteArray:
	bin.seek(int(span[0]))
	return bin.get_buffer(int(span[1]))

func _initialize() -> void:
	var temp := ProjectSettings.globalize_path("res://").path_join("../builds/aurenfall")
	var data = JSON.parse_string(FileAccess.get_file_as_string(temp + ".json"))
	bin = FileAccess.open(temp + ".tmp", FileAccess.READ)
	var scene := Node3D.new()
	scene.name = "Aurenfall"
	var materials := []
	for spec in data.materials:
		var m := StandardMaterial3D.new()
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.vertex_color_use_as_albedo = true
		m.vertex_color_is_srgb = true
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		m.albedo_color = Color(spec.color)
		m.metallic = spec.metal
		m.roughness = spec.rough
		if spec.texture:
			m.albedo_texture = load(BASE + spec.texture)
			if m.albedo_texture == null:
				push_error("Import the texture before baking: " + spec.texture)
				quit(1)
				return
			m.uv1_scale = Vector3(spec.repeat[0],spec.repeat[1],1)
		if spec.alpha > 0:
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			m.alpha_scissor_threshold = spec.alpha
		if spec.glow != "000000":
			m.emission_enabled = true
			m.emission = Color(spec.glow)
			m.emission_energy_multiplier = spec.energy
		materials.append(m)
	var meshes := []
	for spec in data.meshes:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = read_bytes(spec.p).to_vector3_array()
		arrays[Mesh.ARRAY_NORMAL] = read_bytes(spec.n).to_vector3_array()
		if spec.uv:
			arrays[Mesh.ARRAY_TEX_UV] = read_bytes(spec.uv).to_vector2_array()
		if spec.col:
			arrays[Mesh.ARRAY_COLOR] = read_bytes(spec.col).to_color_array()
		else:
			var white := PackedColorArray()
			white.resize(arrays[Mesh.ARRAY_VERTEX].size())
			white.fill(Color.WHITE)
			arrays[Mesh.ARRAY_COLOR] = white
		arrays[Mesh.ARRAY_INDEX] = read_bytes(spec.idx).to_int32_array()
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		mesh.surface_set_material(0,materials[int(spec.mat)])
		meshes.append(mesh)
	for batch in data.batches:
		var buf := read_bytes(batch.buffer).to_float32_array()
		var node := MultiMeshInstance3D.new()
		node.name = str(batch.name).replace(" ","_") + "_" + str(scene.get_child_count())
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = meshes[int(batch.mesh)]
		mm.instance_count = buf.size() / 16
		mm.buffer = buf
		node.multimesh = mm
		if not batch.shadow:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		scene.add_child(node)
		node.owner = scene
		if batch.name == "Aurenfall ground":
			node.name = "Terrain"
			continue
		var radius := float(batch.radius)
		if batch.far:
			node.visibility_range_end = batch.far + radius
		if batch.fine >= 0 and radius < 85:
			var close := MultiMeshInstance3D.new()
			close.name = "Detail"
			close.multimesh = mm.duplicate()
			close.multimesh.mesh = meshes[int(batch.fine)]
			close.cast_shadow = node.cast_shadow
			node.visibility_range_begin = batch.near + radius
			close.visibility_range_end = minf(node.visibility_range_begin, node.visibility_range_end if batch.far else INF)
			node.add_child(close)
			close.owner = scene
	for spec in data.lights:
		var lamp := OmniLight3D.new()
		lamp.position = Vector3(spec[0][0],spec[0][1],spec[0][2])
		lamp.light_color = Color(spec[1])
		lamp.light_energy = 0.65
		lamp.omni_range = clampf(spec[2],2,6)
		lamp.distance_fade_enabled = true
		lamp.distance_fade_begin = 16
		scene.add_child(lamp,true)
		lamp.owner = scene
	var packed := PackedScene.new()
	var result := packed.pack(scene)
	if result == OK:
		result = ResourceSaver.save(packed,BASE + "aurenfall.scn",ResourceSaver.FLAG_COMPRESS)
	print("Aurenfall bake: ", error_string(result), "  ",scene.get_child_count()," batches and lights")
	scene.free()
	quit(result)

