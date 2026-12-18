extends CharacterBody3D
## Flat test field only. Use collision and gravity in the first terrain scene.

@onready var arm: SpringArm3D = $Boom
@onready var body: MeshInstance3D = $Body
var frozen := false


func _ready() -> void:
	arm.add_excluded_object(get_rid())


func _unhandled_input(event: InputEvent) -> void:
	if frozen:
		return
	if event.is_action_pressed("switch_camera"):
		body.visible = not body.visible
		arm.spring_length = 4.0 if body.visible else 0.0
		arm.rotation.x = -0.22 if body.visible else -0.08
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		rotate_y(-event.relative.x * 0.004)
		arm.rotation.x = clampf(arm.rotation.x - event.relative.y * 0.004, -1.1, 0.45)


func _physics_process(delta: float) -> void:
	if frozen:
		return
	var turn := Input.get_axis("turn_left", "turn_right") + Input.get_joy_axis(0, JOY_AXIS_RIGHT_X)
	if absf(turn) > 0.16:
		rotate_y(-turn * delta * 2.3)
	var direction := Input.get_vector("walk_left", "walk_right", "walk_forward", "walk_back")
	var stick := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
	if stick.length() > 0.2:
		direction = stick.limit_length()
	velocity = basis * Vector3(direction.x, 0, direction.y) * 4.0
	move_and_slide()
	position.x = clampf(position.x, -9.0, 9.0)
	position.z = clampf(position.z, -23.0, 3.0)
