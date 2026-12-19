extends SceneTree


func _initialize() -> void:
	call_deferred("_check_map")


func _check_map() -> void:
	var scene := preload("res://main.tscn").instantiate()
	root.add_child(scene)
	scene.begin(false)
	var chart = scene.get_node("HUD/Map")
	var toggle := InputEventAction.new()
	toggle.action = "toggle_map"
	toggle.pressed = true
	scene._unhandled_input(toggle)
	await process_frame
	assert(chart.visible and chart.zoom == 1.0 and chart.pan == Vector2.ZERO)
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	wheel.position = Vector2(460, 120)
	chart._input(wheel)
	assert(chart.zoom < chart.DETAIL_ZOOM)
	chart._input(wheel)
	assert(chart.zoom >= chart.DETAIL_ZOOM and chart.pan.y > 0)
	await process_frame
	chart.zoom_at(10, wheel.position)
	assert(chart.zoom == 5.0)
	var previous: Vector2 = chart.pan
	var drag := InputEventMouseMotion.new()
	drag.button_mask = MOUSE_BUTTON_MASK_LEFT
	drag.relative = Vector2(-25, -30)
	chart._input(drag)
	assert(chart.pan == previous + drag.relative)
	var switch_view := InputEventAction.new()
	switch_view.action = "switch_view_map"
	switch_view.pressed = true
	scene._unhandled_input(switch_view)
	wheel.button_index = MOUSE_BUTTON_WHEEL_DOWN
	chart._input(wheel)
	assert(scene.atlas.current and chart.zoom == 5.0)
	scene._unhandled_input(switch_view)
	for step in 8:
		chart._input(wheel)
	assert(chart.zoom == 1.0 and chart.pan == Vector2.ZERO)
	chart.zoom_at(2, wheel.position)
	scene._unhandled_input(toggle)
	scene._unhandled_input(toggle)
	assert(chart.visible and chart.zoom == 1.0 and chart.pan == Vector2.ZERO)
	print("Map zoom and toggle checks passed.")
	quit()
