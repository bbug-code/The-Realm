extends SceneTree
func _initialize():
	call_deferred("run")

func run():
	var g = load("res://main.tscn").instantiate()
	root.add_child(g)
	g.store = g.Store.new("user://walk_test_%d" % OS.get_process_id())
	g.get_node("MainMenu").play.emit(false)
	while g.intro: g.next_line()
	var input := InputEventAction.new()
	input.action = "interact"
	input.pressed = true
	var distance := 0.0
	for i in g.steps.size():
		var step = g.steps[i]
		if g.point()!=Vector2.ZERO:
			Input.action_press("walk_forward")
			var sprint := InputEventKey.new()
			sprint.keycode = KEY_SHIFT
			sprint.pressed = true
			Input.parse_input_event(sprint.duplicate())
			Input.flush_buffered_events()
			for j in 2400:
				if g.pending or g.idx!=i or g.here().distance_to(step.point)<1.45: break
				g.face(step.point)
				var old = g.here()
				g.player._physics_process(.05)
				distance += old.distance_to(g.here())
				g._process(.05)
			Input.action_release("walk_forward")
			sprint.pressed = false
			Input.parse_input_event(sprint.duplicate())
			Input.flush_buffered_events()
		if g.idx==i and not g.pending:
			g._unhandled_input(input)
		if step.mode=="item":
			var item = "Stale bread" if step.id=="bread" else "Orange crystal"
			for btn in g.ui.layer_root.find_children("*","Button",true,false):
				if btn.text==item:
					btn.pressed.emit()
					break
		while g.lines:
			g._unhandled_input(input)
		if g.ui.modal=="creator":
			for line in g.ui.layer_root.find_children("*","LineEdit",true,false):
				if line.placeholder_text=="Your name": line.text="River"
			for btn in g.ui.layer_root.find_children("*","Button",true,false):
				if btn.text=="Return to the river": btn.pressed.emit()
		if g.idx!=i+1:
			print("Blocked on ",step.id," at ",g.here()," target ",step.point)
			break
	print("Route check: ",g.idx," steps, ",distance," metres")
	var dir=g.store._directory
	for f in DirAccess.get_files_at(dir): DirAccess.remove_absolute(dir.path_join(f))
	if DirAccess.dir_exists_absolute(dir): DirAccess.remove_absolute(dir)
	quit(0 if g.chapter_done else 1)
