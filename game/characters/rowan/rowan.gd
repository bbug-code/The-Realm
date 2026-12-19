extends Node3D
## Keep playback local to this instance so imported animation data stays reusable.

func _ready() -> void:
	var player := find_child("AnimationPlayer", true, false) as AnimationPlayer
	if player == null:
		push_error("Rowan's animation player was not imported.")
		return
	for clip in player.get_animation_list():
		if clip == "RESET":
			continue
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		player.play(clip)
		return
	push_error("Rowan's idle animation is missing.")
