extends Camera3D
## Orbit the playable scene. The presets share the coordinates of the 3D study.
const PLACES = ["Aurenfall","Maplewick","Copperwood","Library","River bend","Ascent","Autumn Citadel","Harvest market","Library interior"]
const VIEWS = [
	[907,304,805,0,59],[917,454,114,.21,58],[866,125,116,-.24,54],
	[913,128,80,-1.05,19],[779,292,217,.35,42],[1142,282,216,-2.91,49],
	[1161,365,115,-.47,58],[1151,364,18,-1.48,18],[913,124,0,0,-11]]
var index := 0
var focus := Vector3.ZERO
var yaw := 0.0
var pitch := 0.0
var distance := 0.0

func select(i: int):
	index = posmod(i,VIEWS.size())
	var v = VIEWS[index]
	focus = $"../Field".at(Vector2(v[0],v[1]))
	focus.y += 3.5
	if index == 3:
		focus.y = 51
	if index == 0:
		focus.y = 28
	distance = v[2]
	yaw = v[3]
	pitch = deg_to_rad(v[4])
	update_camera()

func update_camera():
	if index==8:
		position = Vector3(913,44.18,123.65)
		rotation = Vector3(pitch,yaw,0)
		far = 18
		fov = 75
	else:
		far = 3200
		fov = 46
		position = focus + Vector3(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch))*distance
		look_at(focus)

func handle(event):
	if event is InputEventKey and event.pressed and event.keycode>=KEY_1 and event.keycode<=KEY_9:
		select(event.keycode-KEY_1)
	elif event is InputEventMouseMotion:
		if event.button_mask & MOUSE_BUTTON_MASK_LEFT:
			yaw -= event.relative.x*.006
			pitch = clampf(pitch+event.relative.y*.006,-1.3 if index==8 else .08,1.56)
		elif event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
			focus += (-basis.x*event.relative.x+basis.y*event.relative.y)*distance*.001
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			distance = clampf(distance*(.8 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1.25),4,1300)
	update_camera()
