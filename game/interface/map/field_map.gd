extends Control
## The source terrain uses the original 1254-pixel map coordinates.
const SKETCH = preload("res://interface/map/sketch.jpg")
var sketch := false
var traveler := Vector2.ZERO
var target := Vector2.ZERO
var heading := 0.0
const FOCUS = [Vector2(.24,.23), Vector2(.76,.23), Vector2(.47,.49), Vector2(.23,.78), Vector2(.77,.78)]
const PARCHMENT := preload("res://interface/map/realm.png")
const INK := preload("res://interface/map/Fondamento-Italic.ttf")
const TOWN := preload("res://interface/map/town.svg")
const DETAIL_ZOOM := 1.5
const FOOTER := 56.0
# Town coordinates mark the center of each symbol on the 800-unit parchment.
const TERRITORIES := {
	"Vaelgard": Vector2(167, 135),
	"Aurenfall": Vector2(606, 137),
	"Sunspire": Vector2(248, 583),
	"Eldoria": Vector2(665, 597),
}
const PLACES := {
	"Copperwood": Vector2(552, 84),
	"Maplewick": Vector2(579, 291),
	"Pearlshore": Vector2(116, 643),
	"Peach Grove": Vector2(209, 500),
	"Mistwater": Vector2(747, 637),
	"Willowbend": Vector2(535, 725),
	"Ironpeak": Vector2(126, 83),
	"Pinehaven": Vector2(255, 157),
	"Castle Blackfrost": Vector2(75, 288),
}
var zoom := 1.0
var pan := Vector2.ZERO


func reset_view() -> void:
	sketch = false
	zoom = 1.0
	pan = Vector2.ZERO
	queue_redraw()


func _area() -> Vector2:
	return get_viewport_rect().size - Vector2(0, FOOTER)


func _side() -> float:
	return minf(_area().x, _area().y) * zoom


func _bound_pan() -> void:
	var limit := ((Vector2.ONE * _side() - _area()) / 2).max(Vector2.ZERO)
	pan = pan.clamp(-limit, limit)


func zoom_at(factor: float, point: Vector2) -> void:
	var previous := zoom
	zoom = clampf(zoom * factor, 1.0, 5.0)
	var anchor := point - _area() / 2
	pan = anchor + (pan - anchor) * (zoom / previous)
	_bound_pan()
	queue_redraw()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoom_at(1.3, event.position)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoom_at(1.0 / 1.3, event.position)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		pan += event.relative
		_bound_pan()
		queue_redraw()
	elif event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_RIGHT_SHOULDER: zoom_at(1.3, _area() / 2)
			JOY_BUTTON_LEFT_SHOULDER: zoom_at(1.0 / 1.3, _area() / 2)
	elif event is InputEventKey and event.pressed:
		match event.keycode:
			KEY_EQUAL, KEY_PLUS, KEY_KP_ADD: zoom_at(1.3, _area() / 2)
			KEY_MINUS, KEY_KP_SUBTRACT: zoom_at(1.0 / 1.3, _area() / 2)
			KEY_0, KEY_KP_0, KEY_ESCAPE: reset_view()
			KEY_R:
				sketch = not sketch
				queue_redraw()
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5:
				zoom = 2
				pan = (Vector2(.5,.5)-FOCUS[event.keycode-KEY_1])*_side()
				queue_redraw()


func _process(delta: float) -> void:
	if not is_visible_in_tree() or zoom <= 1.0:
		return
	var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if not direction.is_zero_approx():
		pan -= direction * 550.0 * delta
		_bound_pan()
		queue_redraw()


func _draw_world() -> void:
	_bound_pan()
	var origin := -global_position
	var side := _side()
	var corner := origin + _area() / 2 + pan - Vector2.ONE * side / 2
	draw_rect(Rect2(origin, get_viewport_rect().size), Color("101a19"))
	draw_texture_rect(SKETCH if sketch else PARCHMENT, Rect2(corner, Vector2.ONE * side), false)
	var symbol := Vector2.ONE * side / 27
	for town in PLACES:
		if town != "Castle Blackfrost":
			var center: Vector2 = corner + PLACES[town] * (side / 800.0)
			draw_texture_rect(TOWN, Rect2(center - symbol / 2, symbol), false)
	var forest := "" if sketch else "The Dreadful Forest"
	var size_px := maxi(1, roundi(side / 28))
	var extent := INK.get_string_size(forest, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px)
	draw_set_transform(corner + Vector2(379, 385) * side / 800, deg_to_rad(-5))
	var baseline := Vector2(-extent.x / 2, INK.get_ascent(size_px) - extent.y / 2)
	draw_string(INK, baseline, forest, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, Color("321b0d"))
	draw_set_transform(Vector2.ZERO)
	var labels := PLACES if zoom >= DETAIL_ZOOM else TERRITORIES
	var font := INK
	var pixels := clampi(roundi(side / 44), 14, 32) if zoom >= DETAIL_ZOOM else clampi(roundi(side / 24), 14, 36)
	for title in labels:
		var pos: Vector2 = corner + labels[title] * (side / 800.0)
		if zoom >= DETAIL_ZOOM and title != "Castle Blackfrost":
			pos.y += 15 * side / 800
		var width := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, pixels).x
		pos.x = clampf(pos.x - width / 2, corner.x + 6, corner.x + side - width - 6)
		pos.y += font.get_ascent(pixels)
		draw_string_outline(font, pos, title, HORIZONTAL_ALIGNMENT_LEFT, -1, pixels, 5, Color("f7dfb2"))
		draw_string(font, pos, title, HORIZONTAL_ALIGNMENT_LEFT, -1, pixels, Color("321b0d"))
	if target != Vector2.ZERO:
		var mark := corner + target * side/1254
		draw_circle(mark,10,Color("41271c"))
		draw_circle(mark,7,Color("ffc859"))
	var here := corner + traveler * side/1254
	draw_circle(here,12,Color("fff3cf"))
	draw_set_transform(here,-heading)
	draw_colored_polygon(PackedVector2Array([Vector2(0,-12),Vector2(-8,9),Vector2(0,5),Vector2(8,9)]),Color("993529"))
	draw_set_transform(Vector2.ZERO)
	var bar := origin + Vector2(0, _area().y)
	draw_rect(Rect2(bar, Vector2(_area().x, FOOTER)), Color("101a19"))
	var hint := "%d%%     Wheel  Zoom     Drag  Pan     0  Fit     1–5  Regions     R  Sketch     Tab  3D Aurenfall     M  Close" % roundi(zoom*100)
	draw_string(get_theme_default_font(),bar+Vector2(0,35),hint,HORIZONTAL_ALIGNMENT_CENTER,_area().x,18,Color("f6dfae"))

func _draw():
	_draw_world()