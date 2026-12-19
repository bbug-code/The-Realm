extends SceneTree
var bad := false
func check(ok, description):
	if not ok:
		push_error(description)
		bad = true

func _initialize():
	call_deferred("run")

func run():
	var game = load("res://main.tscn").instantiate()
	root.add_child(game)
	game.begin(false)
	var dir = "user://chapter_test_%d"%OS.get_process_id()
	game.store = game.Store.new(dir)
	check(game.quests.size()==3,"Missing quests")
	check(game.field.get_child_count()>2500,"Missing batches")
	check(game.field.on_land(game.here()),"Invalid campsite")
	for view in 9:
		game.atlas.select(view)
	game.map_toggle()
	check(game.chart.visible,"Map")
	game.map_toggle()
	while game.intro:
		game.next_line()
	for i in game.steps.size():
		var step = game.steps[i]
		var key = step.id
		check(game.idx==i,key)
		check(game.tr(step.text_key)!=step.text_key,"Missing text "+step.text_key)
		if step.point!=Vector2.ZERO:
			check(game.field.on_land(step.point),"Off terrain "+key)
			if not game.player.room:
				game.player.position = game.field.at(step.point)
		if step.mode=="item":
			var item = "Stale bread" if key=="bread" else "Orange crystal"
			check(item in game.state.story_flags.items,"Missing "+item)
			game.ui.inventory()
			game.use_item(item,null)
		else:
			game.interact()
		while game.lines:
			game._process(.02)
			game.next_line()
		if key=="river":
			check(game.ui.modal=="creator","Create character")
			for line in game.ui.layer_root.find_children("*","LineEdit",true,false):

				if line.placeholder_text=="Your name": line.text="River"
			for btn in game.ui.layer_root.find_children("*","Button",true,false):

				if btn.text=="Return to the river":
					btn.pressed.emit()

		if key=="rescue":
			check("Sleeping pixie" in game.state.story_flags.items,"Pixie slot")
		if key=="book":
			check(game.state.story_flags.coins==6,"Three jobs")
			check(game.state.story_flags.jobs.size()==3,"Job count")
		if key=="second":
			check(game.state.can_guide(),"Pledge")
			check(game.state.story_flags.items.count("")==7,"Inventory")
			game.guiding=true
		game._process(.016)
		game.save_game()
		game.restore_game()
		check(game.idx==i+1,"Save "+key)
		check(game.state.appearance.get("name")=="River","Name")
		if bad:
			break
	game.ui.journal()
	game.close_menu()
	check(game.chapter_done,"Incomplete chapter")
	for file in DirAccess.get_files_at(dir):
		DirAccess.remove_absolute(dir.path_join(file))
	DirAccess.remove_absolute(dir)
	print("Chapter test: ",game.idx,"/",game.steps.size()," objectives, errors: ",bad)
	quit(1 if bad else 0)
