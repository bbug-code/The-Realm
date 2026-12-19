extends SceneTree

func _initialize() -> void:
	call_deferred("test_motion")

func test_motion() -> void:
	var actor = load("res://characters/durgan/durgan.tscn").instantiate()
	root.add_child(actor)
	var player: AnimationPlayer = actor.player
	var rig: Skeleton3D = actor.find_children("*", "Skeleton3D", true, false)[0]
	assert(rig.get_bone_count() == 19)
	for clip in [&"Idle", &"Walk", &"Run"]:
		actor.set_motion(clip != &"Idle", clip == &"Run")
		assert(player.current_animation == clip)
		var length := player.current_animation_length
		# Let the crossfade complete across multiple updates before comparing poses.
		for i in range(30):
			player.advance(length / 30.0)
		var joint := rig.find_bone("Chest" if clip == &"Idle" else "Thigh.L")
		assert(joint >= 0)
		var start := rig.get_bone_pose_rotation(joint)
		player.advance(length * 0.25)
		assert(start.angle_to(rig.get_bone_pose_rotation(joint)) > 0.005)
		player.advance(length * 0.75)
		assert(player.is_playing())
		assert(start.angle_to(rig.get_bone_pose_rotation(joint)) < 0.005)
		print(clip, " loop passed (", length, " s)")
	quit()
