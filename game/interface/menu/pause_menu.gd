extends ColorRect

const Menu = preload("res://interface/menu/main_menu.gd")

var resume: Button


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	hide()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	color = Color("060e19e6")
	var center := CenterContainer.new()
	add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var column := VBoxContainer.new()
	center.add_child(column)
	column.add_theme_constant_override("separation", 16)
	Menu.add_label(column, "PAUSED", 54, Menu.GOLD)
	resume = Menu.add_button(column, "Resume Game", _resume)
	Menu.add_button(column, "Return to Main Menu", _return_to_menu)
	Menu.add_label(column, "Returning to the menu discards unsaved progress.", 19, Menu.IVORY)
	Menu.add_label(column, "Press P to resume", 18, Menu.GOLD)


func _input(event: InputEvent) -> void:
	if get_viewport().gui_get_focus_owner() is LineEdit:
		return
	if not event.is_action_pressed("pause_game"):
		return
	get_viewport().set_input_as_handled()
	if visible:
		_resume()
	else:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		get_tree().paused = true
		show()
		resume.grab_focus()


func _resume() -> void:
	hide()
	get_tree().paused = false
	get_parent().game.freeze()


func _return_to_menu() -> void:
	var tree := get_tree()
	tree.paused = false
	var result := tree.reload_current_scene()
	if result != OK:
		tree.paused = true
		push_error(error_string(result))
