extends CharacterBody3D
var room := ""
@onready var field = $"../Field"

@onready var arm: SpringArm3D = $Boom
@onready var body: MeshInstance3D = $Body
var frozen := false


func _ready() -> void:
	arm.add_excluded_object(get_rid())
	body.hide()
	arm.spring_length = 0
	arm.rotation.x = -0.12
	$Boom/Camera3D.far = 750


func _unhandled_input(event: InputEvent) -> void:
	if frozen:
		return
	if event.is_action_pressed("switch_camera"):
		$Avatar.visible = not $Avatar.visible
		arm.spring_length = 4.0 if $Avatar.visible else 0.0
		arm.rotation.x = -0.22 if $Avatar.visible else -0.08
	if event is InputEventMouseMotion and (Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)):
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
	var speed := 10.0 if Input.is_key_pressed(KEY_SHIFT) else 4.8
	velocity = basis * Vector3(direction.x, 0, direction.y) * speed
	var step := velocity * delta
	for offset in [Vector2(step.x,0),Vector2(0,step.z)]:
		var p: Vector2 = Vector2(position.x,position.z) + offset
		if room == "inn":
			p = p.clamp(Vector2(909.5,475.5),Vector2(916.5,482.5))
			position = Vector3(p.x,100,p.y)
		elif room == "library":
			p = p.clamp(Vector2(912,122.8),Vector2(914,124.4))
			position = Vector3(p.x,42.58,p.y)
		elif field.on_land(p):
			position = field.at(p)