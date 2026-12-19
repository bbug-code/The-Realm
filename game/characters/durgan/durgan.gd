extends Node3D

## The parent controller handles translation. Clips play in place.
@onready var player: AnimationPlayer = $Model.find_child("AnimationPlayer", true, false)

func _ready() -> void:
	for clip in [&"Idle", &"Walk", &"Run"]:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	set_motion(false, false)

func set_motion(moving: bool, running: bool) -> void:
	var clip: StringName = &"Idle"
	if moving:
		clip = &"Run" if running else &"Walk"
	if player.current_animation != clip:
		player.play(clip, 0.18)
