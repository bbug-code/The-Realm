extends Node3D

@onready var camera: Camera3D = $Camera

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		$Rowan.rotate_y(event.relative.x * 0.01)
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			camera.size = maxf(0.52, camera.size / 1.15)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			camera.size = minf(2.05, camera.size * 1.15)
		camera.position.y = 1.93 - camera.size * 0.48
	if event.is_action_pressed("ui_accept"):
		var player := $Rowan.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if player.is_playing():
			player.pause()
		else:
			player.play()
