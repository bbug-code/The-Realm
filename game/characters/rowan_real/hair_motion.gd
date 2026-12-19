extends SkeletonModifier3D
## Layer movement on the authored idle without changing bone lengths.
## Each pair is angular frequency (rad/s) and response to acceleration.
const CHAINS := {
	"fall": [13.0, 1.0], "plait": [11.8, 0.82],
	"veilL": [12.1, 1.08], "veilR": [13.6, 0.96],
	"curlL": [16.0, 0.48], "curlR": [15.0, 0.47],
}

var guides: Array[Dictionary] = []
var previous: Transform3D
var previous_velocity := Vector3.ZERO
var last_head := Basis.IDENTITY
var head: int
var chest: int
var initialized := false


func _ready() -> void:
	var skeleton := get_skeleton()
	head = skeleton.find_bone("head")
	chest = skeleton.find_bone("chest")
	for chain: String in CHAINS:
		for index in 3:
			var id := skeleton.find_bone(chain + str(index))
			if id < 0:
				continue
			guides.append({
				"id": id, "front": chain.begins_with("curl"),
				"rate": CHAINS[chain][0] - 1.5 * index,
				"gain": CHAINS[chain][1] * [0.18, 0.46, 0.64][index],
				"angle": Vector3.ZERO, "speed": Vector3.ZERO,
			})


func _process_modification() -> void:
	var skeleton := get_skeleton()
	var current := skeleton.global_transform.orthonormalized()
	var neck := skeleton.get_bone_global_pose(head).basis.orthonormalized()
	var torso := skeleton.get_bone_global_pose(chest).basis.orthonormalized()
	var elapsed := get_process_delta_time()
	var travel := current.origin - previous.origin
	if not initialized or elapsed <= 0.0 or elapsed > 0.15 or travel.length() > 1.5:
		previous = current
		previous_velocity = Vector3.ZERO
		last_head = neck
		initialized = true
		for guide in guides:
			guide.angle = Vector3.ZERO
			guide.speed = Vector3.ZERO
		return
	var velocity := travel / elapsed
	var acceleration := current.basis.inverse() * (velocity - previous_velocity) / elapsed
	var spin := (previous.basis.inverse() * current.basis).get_euler()
	# Head turns already drive the baked idle. Add a smaller live response.
	spin += (neck * last_head.inverse()).get_euler() * 0.3
	spin = (spin / elapsed).limit_length(5.0)
	previous = current
	last_head = neck
	previous_velocity = velocity
	var steps := ceili(elapsed * 120.0)
	var dt := elapsed / steps
	for guide in guides:
		var gain: float = guide.gain
		var rate: float = guide.rate
		var angle: Vector3 = guide.angle
		var speed: Vector3 = guide.speed
		var side := -1.0 if guide.front else 1.0
		var drive := Vector3(acceleration.z + side * acceleration.y * 0.32, 0, -acceleration.x)
		drive = drive.limit_length(18.0) * 1.25 - spin * rate
		drive.z += side * spin.y * rate * 0.68
		for step in steps:
			speed += (drive * gain - angle * rate * rate - speed * 1.55 * rate) * dt
			angle += speed * dt
			# Limit inward pitch in the torso frame. Front locks have much
			# less clearance beside the jaw than the rear layers over armor.
			var pitch := clampf(angle.x * side, -0.008 * gain, 0.10 * gain)
			var bounded := Vector3(pitch * side, angle.y, angle.z).limit_length(0.12 * gain)
			if bounded != angle:
				var normal := (angle - bounded).normalized()
				speed -= normal * maxf(0.0, speed.dot(normal))
				angle = bounded
		guide.angle = angle
		guide.speed = speed
		var id: int = guide.id
		var parent := skeleton.get_bone_parent(id)
		var basis := skeleton.get_bone_global_pose(parent).basis.orthonormalized()
		var local := basis.inverse() * torso
		var swing := local * Basis.from_euler(angle) * local.inverse()
		skeleton.set_bone_pose_rotation(id, swing.get_rotation_quaternion() * skeleton.get_bone_pose_rotation(id))
