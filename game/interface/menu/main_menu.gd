extends TextureRect

signal play(from_save: bool)

const GOLD := Color("e6bc78")
const IVORY := Color("fff1d5")

var choices := VBoxContainer.new()
var guide := VBoxContainer.new()
var message := Label.new()
var tutorial: Button
var back: Button


func _ready() -> void:
	var font := SystemFont.new()
	font.font_names = PackedStringArray(["Georgia", "Times New Roman", "serif"])
	theme = Theme.new()
	theme.default_font = font

	var panel := ColorRect.new()
	panel.color = Color("060e19b8")
	add_child(panel)
	panel.anchor_right = 1.0 / 3.0
	panel.anchor_bottom = 1.0
	var edge := ColorRect.new()
	edge.color = Color("dfba7977")
	panel.add_child(edge)
	edge.anchor_left = 1
	edge.anchor_right = 1
	edge.anchor_bottom = 1
	edge.offset_left = -1

	var center := CenterContainer.new()
	panel.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var column := VBoxContainer.new()
	column.custom_minimum_size.x = 326
	column.add_theme_constant_override("separation", 0)
	center.add_child(column)
	add_label(column, "T  H  E", 24, GOLD)
	add_label(column, "REALM", 82, IVORY)
	add_label(column, "──────   ◇   ──────", 20, GOLD)
	column.add_spacer(false).custom_minimum_size.y = 44
	column.add_child(choices)
	choices.add_theme_constant_override("separation", 10)
	var start := add_button(choices, "Start New Game", play.emit.bind(false))
	add_button(choices, "Load Game", play.emit.bind(true))
	tutorial = add_button(choices, "Tutorial", _show_guide.bind(true))
	add_button(choices, "Close Game", get_tree().quit)
	column.add_child(guide)
	guide.hide()
	add_label(guide, "Tutorial", 30, GOLD)
	add_label(guide, "Walk with WASD. Turn with the arrows.\nPress V to change your view.\n\nE interacts and advances dialogue.\nShift sprints. I opens your satchel.\nJ opens your journal. G guides you.\n\nM opens the map. Tab for 3D.\nF5 saves. F9 loads.\nP pauses or resumes the game.", 19, IVORY)
	back = add_button(guide, "Back", _show_guide.bind(false))
	column.add_child(message)
	message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	message.add_theme_font_size_override("font_size", 19)
	message.add_theme_color_override("font_color", GOLD)
	message.custom_minimum_size.y = 48
	start.grab_focus()


static func add_label(parent: Control, caption: String, points: int, color: Color) -> void:
	var label := Label.new()
	label.text = caption
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size", points)
	label.add_theme_color_override("font_color", color)
	parent.add_child(label)


static func add_button(parent: Control, caption: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = caption
	button.custom_minimum_size.y = 56
	button.add_theme_font_size_override("font_size", 28)
	button.add_theme_color_override("font_color", IVORY)
	var highlight := StyleBoxFlat.new()
	highlight.bg_color = Color("d8a66029")
	highlight.border_color = GOLD
	highlight.border_width_top = 1
	highlight.border_width_bottom = 1
	button.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	for mode in ["focus", "hover", "pressed"]:
		button.add_theme_stylebox_override(mode, highlight)
		button.add_theme_color_override("font_" + mode + "_color", GOLD)
	button.pressed.connect(action)
	button.mouse_entered.connect(button.grab_focus)
	parent.add_child(button)
	return button


func _show_guide(open: bool) -> void:
	message.text = ""
	choices.visible = not open
	guide.visible = open
	(back if open else tutorial).grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if guide.visible and event.is_action_pressed("ui_cancel"):
		_show_guide(false)
		get_viewport().set_input_as_handled()


func show_error(result: Error) -> void:
	message.text = "No saved game found." if result == ERR_FILE_NOT_FOUND else "Could not load the saved game."
