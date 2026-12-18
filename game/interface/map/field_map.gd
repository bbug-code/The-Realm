extends Control
## Debug survey grid. Production parchment belongs behind a separate discovery mask.
const GRID := Vector2i(10, 13)
const CELL := 32
var player_cell := Vector2i.ZERO
var known: Dictionary = {}


func survey(point: Vector3, discoveries: Dictionary) -> void:
	var x := clampi(floori((point.x + 10.0) / 2.0), 0, GRID.x - 1)
	var y := clampi(floori((point.z + 23.0) / 2.0), 0, GRID.y - 1)
	player_cell = Vector2i(x, y)
	known = discoveries
	known[_key(x, y)] = true


func _key(x: int, y: int) -> String:
	return "test_field/%d/%d" % [x, y]


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("17252c"))
	for y in GRID.y:
		for x in GRID.x:
			var shade := Color("ebcc94") if known.has(_key(x, y)) else Color("626969")
			draw_rect(Rect2(x * CELL, y * CELL, CELL - 1, CELL - 1), shade)
	draw_circle(Vector2(player_cell * CELL) + Vector2.ONE * CELL * 0.5, 8, Color("912c25"))
