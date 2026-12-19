extends Node3D

const State = preload("res://systems/state/realm_state.gd")
const Store = preload("res://systems/saves/save_store.gd")
const Clock = preload("res://systems/time/world_clock.gd")
const Chapter = preload("res://quests/chapter_01.tres")
const INTRO = [
	"Ten years ago|My little sister laughs and runs ahead. Mother takes my hand. Then the woods fall silent.",
	"Ten years ago|A growl. Glowing eyes between the trees. Mother’s hand slips from mine. Father shouts one word.",
	"Father|Run!",
	"The years that followed|A hand held out in the rain. A family eating together through an inn window. My first few coins for carrying firewood.",
	"The years that followed|In the libraries of Sunspire and Aurenfall I searched for the wolves, the black castle and the fog that killed the forest.",
	"The years that followed|Ten years alone. Another mark on my map. The eyes of a shadow wolf in the dark.",
	"Father|Run!"
]
const CHASE = ["escape","water"]
const ASCENT = [Vector2(1149,332),Vector2(1178,314),Vector2(1168,301),Vector2(1104,290),Vector2(1112,276),Vector2(1173,261),Vector2(1180,248),Vector2(1147,228),Vector2(1114,222),Vector2(1091,238)]
var state := State.new()
var store := Store.new("user://chapter_dev" if OS.is_debug_build() else "user://chapter")
var clock := Clock.new()
var quests := []
var steps := []
var lines := []
var idx := 0
var intro := true
var pending := false
var guiding := false
var seconds := 0.0
var message := ""
var timeout := 0.0
var route := []
var chapter_done := false
@onready var player = $Player
@onready var field = $Field
@onready var chart = $HUD/Map
@onready var ui = $HUD
@onready var atlas = $Atlas
@onready var env = $Sky.environment
@onready var camera = $Player/Boom/Camera3D

func _ready():
	preload("res://systems/input/default_bindings.gd").install()
	var settings = preload("res://systems/settings/local_settings.gd").new()
	if settings.read()==OK:
		settings.apply_audio()
	for key in Chapter.quest_ids:
		var q = load("res://quests/%s.tres" % key)
		quests.append(q)
		for step in q.objectives:
			var row = step.duplicate(true)
			row.quest = key
			row.title = tr(q.title_key)
			steps.append(row)
	state.location_id = "aurenfall"
	state.story_flags = {"items":["Small dagger","Stale bread","","","","","",""],"coins":3,"hp":70,"jobs":[],"step":0}
	player.position = field.at(Vector2(835,390))
	player.rotation.y = -PI/2
	field.box(field,field.at(Vector2(834,388))+Vector3.UP*.03,Vector3(1.1,.09,.78),"302823")
	build_avatar()
	for animator in $Pixie.find_children("*","AnimationPlayer",true,false):
		for clip in animator.get_animation_list():
			if clip!="RESET":
				animator.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
				animator.play(clip)
				break
	lines = INTRO.duplicate()
	set_stage()
	freeze()

	process_mode = PROCESS_MODE_DISABLED
	ui.hide()
	$MainMenu.play.connect(begin)

func begin(from_save):
	if from_save:
		var result = restore_game()
		if result != OK:
			$MainMenu.show_error(result)
			return
	$MainMenu.hide()
	var pause = preload("res://interface/menu/pause_menu.gd").new()
	pause.theme = $MainMenu.theme
	ui.add_child(pause)
	$MainMenu.queue_free()
	ui.show()
	process_mode = PROCESS_MODE_INHERIT
	freeze()

func build_avatar():
	player.body.hide()
	var puppet := Node3D.new()
	puppet.name = "Avatar"
	player.add_child(puppet)
	for spec in [
		["Coat",0,1,0,.53,.67,.32],["Face",0,1.54,0,.38,.44,.34],["Hair",0,1.8,0,.43,.16,.4],
		["Back",0,1.49,.18,.42,.5,.12],["Cape",0,1,.2,.61,.9,.06],
		["Belt",0,.87,0,.57,.11,.37],["Bag",.29,.85,.06,.23,.29,.26]]:
		var item = field.box(puppet,Vector3(spec[1],spec[2],spec[3]),Vector3(spec[4],spec[5],spec[6]),"734733")
		item.name = spec[0]
	for s in [-1,1]:
		for spec in [["Boot",.14,.34,0,.2,.68,.24],["Arm",.35,1.1,0,.16,.49,.24],["Hand",.35,.81,0,.14,.18,.18],
			["Eye",.088,1.56,-.178,.052,.04,.02],["Ear",.207,1.54,0,.06,.11,.08],["Mark",.119,1.48,-.178,.035,.018,.02]]:
			var item = field.box(puppet,Vector3(spec[1]*s,spec[2],spec[3]),Vector3(spec[4],spec[5],spec[6]),"402e26")
			item.name = spec[0]+str(s)
	style_avatar(puppet)
	puppet.hide()

func style_avatar(puppet):
	var a = state.appearance
	var tones = {"peach":"f3c49e","amber":"b97449","umber":"77452e","black":"291d20","silver":"c9c9c9","brown":"734733","hazel":"946e36","green":"355237","blue":"354e83"}
	for item in puppet.get_children():
		var k = item.name.trim_suffix("1").trim_suffix("-")
		var color = ""
		match k:
			"Face","Hand","Ear": color = tones[a.get("skin","peach")]
			"Eye": color = tones[a.get("eyes","green")]
			"Hair","Back": color = tones[a.get("hair_color","brown")]
			"Coat","Arm": color = "285257"
			"Cape": color = "943f34"
		if color:
			var mat = item.mesh.material.duplicate()
			mat.albedo_color = Color(color)
			item.material_override = mat
		if k=="Mark": item.visible = a.get("markings")=="freckles"
		if k=="Ear": item.scale.y = 2 if a.get("ears")=="pointed" else 1
	puppet.scale.x = 1.12 if a.get("body")=="base_b" else 1
	puppet.get_node("Face").scale.x = .89 if a.get("face")=="face_b" else 1
	puppet.get_node("Back").visible = a.get("hair")!="short"
	puppet.get_node("Back").scale.x = .4 if a.get("hair")=="braided" else 1
	puppet.get_node("Cape").visible = a.get("clothing")=="cloak"

func step_id():
	return "done" if chapter_done else steps[idx].id

func objective():
	return "Explore Aurenfall" if chapter_done else tr(steps[idx].text_key)

func point() -> Vector2:
	return Vector2.ZERO if chapter_done else steps[idx].point

func here() -> Vector2:
	return Vector2(player.position.x,player.position.z)

func set_stage():
	chapter_done = idx == steps.size()
	var key = step_id()
	state.story_flags.step = idx
	state.tracked_quest = "" if chapter_done else steps[idx].quest
	if not chapter_done:
		state.quest_stages[state.tracked_quest] = key
	field.forest.visible = key in ["tear","enter","find","rescue","escape","water"]
	field.tear.visible = field.forest.visible
	field.cage.visible = key in ["find","rescue"]
	field.wolf.visible = key in CHASE
	field.inn.visible = key in ["pillow","sleep"]
	player.room = "inn" if field.inn.visible else ("library" if key=="book" else "")
	if player.room:
		player.get_node("Avatar").hide()
		player.arm.spring_length = 0
	field.fire.position = field.at(Vector2(1057,276))
	field.fire.visible = key in ["talk","done"]
	field.bed.visible = key in ["river","wash","bread","light","talk","done"]
	field.bed.position = field.at(Vector2(833,390) if key in ["river","wash","bread"] else Vector2(1055,276)) + Vector3.UP*.1
	if key in CHASE:
		field.wolf.scale = Vector3.ONE
		field.wolf.position = player.position + Vector3(0,0,10)
	if chapter_done:
		guiding = false
	update_sky()

func update_sky():
	var dark = step_id() in ["find","rescue","escape"]
	var light = clock.daylight(state.hour)
	env.ambient_light_energy = .32 if dark else .35+.31*light
	$Sun.light_energy = .14 if dark else .19+.61*light
	env.background_color = Color("171621") if dark else Color("252435").lerp(Color("c5dbed"),minf(light*1.8,1))
	env.fog_enabled = not atlas.current and player.room==""
	env.fog_light_color = Color("272531") if dark else env.background_color
	env.fog_density = .085 if dark else .0035
	env.fog_light_energy = .74 if dark else .88

func freeze():
	player.frozen = intro or not lines.is_empty() or chart.visible or atlas.current or ui.modal!=""
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if player.frozen else Input.MOUSE_MODE_CAPTURED
	ui.plate.visible = not chart.visible and not ui.modal
	ui.tracker.visible = ui.plate.visible and not intro
	ui.marker.visible = false

func close_menu():
	ui.close()
	freeze()

func notify(copy):
	message = copy
	timeout = 3

func map_toggle():
	if chart.visible or atlas.current:
		chart.hide()
		camera.make_current()
	else:
		chart.reset_view()
		chart.traveler = here()
		chart.heading = player.rotation.y
		chart.target = point()
		chart.show()
	update_sky()
	freeze()

func _unhandled_input(event):
	var key = event.keycode if event is InputEventKey and event.pressed and not event.echo else 0
	if ui.modal:
		if ui.modal!="creator" and key in [KEY_ESCAPE,KEY_I,KEY_J]:
			close_menu()
		return
	if event.is_action_pressed("toggle_map"):
		map_toggle()
		return
	if chart.visible or atlas.current:
		if event.is_action_pressed("switch_view_map"):
			if chart.visible:
				chart.hide()
				atlas.make_current()
				atlas.select(0)
			else:
				camera.make_current()
				chart.show()
			update_sky()
			freeze()
		elif atlas.current:
			atlas.handle(event)
		return
	if event.is_action_pressed("quick_load"):
		restore_game()
		return
	if intro or lines:
		if intro and key==KEY_SPACE:
			lines.clear()
			intro = false
			freeze()
		elif event.is_action_pressed("interact") or key==KEY_ENTER:
			next_line()
		return
	if event.is_action_pressed("quick_save"):
		save_game()
	elif key==KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif key==KEY_I:
		ui.inventory()
		freeze()
	elif key==KEY_J:
		ui.journal()
		freeze()
	elif event.is_action_pressed("toggle_guidance") and state.can_guide() and not chapter_done:
		guiding = not guiding
	elif event.is_action_pressed("wait_six_hours") and step_id() not in CHASE:
		state.hour = (state.hour+6)%24
		update_sky()
	elif event.is_action_pressed("interact") and not chapter_done:
		if steps[idx].mode=="item":
			ui.inventory()
			freeze()
		elif here().distance_to(point())<=3.4:
			interact()

func next_line():
	if lines:
		lines.pop_front()
	if not lines:
		if intro:
			intro = false
		elif pending:
			pending = false
			if step_id()=="river":
				ui.creator()
			else:
				advance()
	freeze()

func interact():
	if pending or chapter_done or intro:
		return
	lines.clear()
	for code in steps[idx].lines:
		lines.append(tr(code))
	if lines:
		pending = true
		freeze()
	else:
		advance()

func use_item(item,info):
	var needed = "Stale bread" if step_id()=="bread" else "Orange crystal"
	if not chapter_done and steps[idx].mode=="item" and item==needed:
		close_menu()
		interact()
	elif item=="Small dagger":
		info.text = "A small, sturdy blade. Use E at a locked cage."
	elif item=="Sleeping pixie":
		info.text = "Her chest rises and falls. She is still asleep."
	else:
		info.text = objective()

func take(item):
	var bag = state.story_flags.items
	var i = bag.find(item)
	if i>=0:
		bag[i] = ""

func give(item):
	var bag = state.story_flags.items
	bag[bag.find("")] = item

func face(p: Vector2):
	var d := p-here()
	if d.length()>.01:
		player.rotation.y = atan2(-d.x,-d.y)
		player.arm.rotation.x = -.13

func advance():
	var key = step_id()
	var f = state.story_flags
	match key:
		"bread":
			take("Stale bread")
			f.hp = 85
			face(Vector2(769,394))
		"enter":
			player.position = field.at(Vector2(769,401))
			face(Vector2(769,416))
		"rescue":
			state.rescue()
			give("Sleeping pixie")
			face(Vector2(769,398))
		"escape":
			player.position = field.at(Vector2(769,395))
			face(Vector2(856,390))
		"water": f.hp = 80
		"check": face(Vector2(904,454))
		"meal":
			f.coins -= 1
			f.hp = 100
		"inn":
			f.coins -= 2
			player.position = Vector3(913,100,480)
			face(Vector2(912,477))
		"pillow": take("Sleeping pixie")
		"sleep":
			give("Sleeping pixie")
			state.hour = 8
			player.position = field.at(Vector2(913,473))
			face(Vector2(920,462))
		"wood","kindling": give("Firewood")
		"wood_pay":
			take("Firewood")
			f.jobs.append("A Helping Hand")
			f.coins += 2
		"trap_one","trap_two": give("Snare")
		"trap_pay":
			take("Snare")
			take("Snare")
			f.jobs.append("An Empty Snare")
			f.coins += 2
		"pages": give("Manuscripts")
		"library":
			take("Manuscripts")
			player.position = Vector3(913,42.58,123.65)
			face(Vector2(913,122))
		"book":
			f.jobs.append("Forgotten Pages")
			f.coins += 2
			player.position = field.at(Vector2(917,131))
			face(Vector2(1144,352))
		"buy":
			f.coins -= 6
			give("Orange crystal")
			give("Orange crystal")
		"first": take("Orange crystal")
		"second":
			take("Orange crystal")
			take("Sleeping pixie")
			state.pledge()
			route = ASCENT.duplicate()
			lines = ["Companion gained|Evangeline   ·   Pixie   ·   Follow Trail unlocked","Quest complete|A Little Bit of Magic"]
		"light":
			take("Firewood")
			state.hour = 19
			face(Vector2(1057,276))
		"talk": lines = ["Chapter One complete|A Flicker of Hope"]
	idx += 1
	if idx==steps.size() or steps[idx].quest!=state.tracked_quest:
		state.quest_stages[state.tracked_quest]="complete"
	set_stage()
	freeze()
	if key in ["sleep","book","second","talk"]:
		save_game()

func save_game():
	state.hour_elapsed = clock.elapsed
	state.position = player.position
	state.story_flags.yaw = player.rotation.y
	state.story_flags.route_left = route.size()
	var result = store.save_state(state)
	notify("Saved" if result==OK else error_string(result))

func restore_game():
	var loaded = State.new()
	var result = store.load_state(loaded)
	if result!=OK or not loaded.story_flags.has("step") or loaded.story_flags.step < 0 or loaded.story_flags.step > steps.size():
		notify("No chapter save available")
		return result if result!=OK else ERR_FILE_CORRUPT
	state = loaded
	clock.elapsed = state.hour_elapsed
	idx = int(state.story_flags.step)
	intro = false
	pending = false
	lines.clear()
	guiding = false
	player.position = state.position
	player.rotation.y = state.story_flags.yaw
	style_avatar(player.get_node("Avatar"))
	route = ASCENT.slice(ASCENT.size()-int(state.story_flags.get("route_left",0))) if step_id()=="camp" else []
	set_stage()
	freeze()
	notify("Loaded")
	return OK

func _process(delta):
	seconds += delta
	timeout -= delta
	var key = step_id()
	if chart.visible:
		return
	if atlas.current:
		ui.tracker.text = "A U R E N F A L L    /    3D"
		ui.speaker.text = atlas.PLACES[atlas.index]
		ui.dialogue.text = "1  Overview     2  Maplewick     3  Copperwood     4  Treehouse     5  River\n6  Ascent     7  Citadel     8  Market     9  Library"
		ui.hint.text = "Drag to orbit   ·   Right drag to pan   ·   Wheel to zoom   ·   Tab  Parchment   ·   M  Close"
		return
	if ui.modal:
		return
	if not player.frozen:
		var hour = clock.tick(state.hour,delta)
		if hour!=state.hour:
			state.hour = hour
			update_sky()
		if not chapter_done and steps[idx].mode=="auto" and here().distance_to(point())<2.3:
			interact()
			key = step_id()
		if key in CHASE and not pending:
			var wolf = field.wolf
			var p := Vector2(wolf.position.x,wolf.position.z).move_toward(here(),delta*6.25)
			wolf.position = field.at(p)
			if p.distance_to(here())<1.3:
				player.position = field.at(Vector2(769,414) if key=="escape" else Vector2(769,395))
				wolf.position = player.position + Vector3(0,0,10)
				face(point())
				notify("The wolf caught you. Hold Shift and run!")
			else:
				wolf.look_at(Vector3(player.position.x,wolf.position.y,player.position.z))
	if pending and key=="water":
		field.wolf.position = field.wolf.position.move_toward(player.position,delta*17)
		if field.wolf.position.y < .15:
			field.wolf.scale = field.wolf.scale.lerp(Vector3.ONE*.001,minf(1,delta*8))
	update_pixie()
	ui.marker.hide()
	ui.tracker.text = "CHAPTER  I     /     A Flicker of Hope         ·         %02d:%02d         ·         %d coins         ·         %d HP" % [state.hour,clock.minute(),state.story_flags.coins,state.story_flags.hp]
	if lines:
		var parts = lines[0].split("|",true,1)
		ui.speaker.text = parts[0] if parts[0]!="Traveler" else state.appearance.get("name","Traveler")
		ui.dialogue.text = parts[1]
		ui.hint.text = "E   Continue      ·      Space   Skip dream      ·      F9   Load" if intro else "E   Continue"
	else:
		ui.speaker.text = "Chapter One complete" if chapter_done else steps[idx].title
		ui.dialogue.text = objective()
		ui.hint.text = "I   Satchel      J   Journal      M   Map      V   Camera      Shift   Sprint      F5 / F9   Save / Load"
		if point()!=Vector2.ZERO:
			var dist = here().distance_to(point())
			var dest = field.at(point()) + Vector3.UP*1.8
			if player.room:
				dest.y = player.position.y+1.2
			var screen = camera.unproject_position(dest)
			if camera.is_position_behind(dest):
				screen.x = 60 if camera.to_local(dest).x<0 else 1220
				screen.y = 340
			ui.marker.position = screen.clamp(Vector2(84,92),Vector2(1196,509))-Vector2(72,27)
			ui.marker.text = "◆  %d m" % ceili(dist)
			ui.marker.show()
			if dist<=3.4 and steps[idx].mode=="use":
				ui.dialogue.text = "[ E ]   " + objective()
	if timeout>0:
		ui.hint.text = message

func update_pixie():
	var key = step_id()
	$Trail.hide()
	$Pixie.visible = field.cage.visible or key in ["sleep","second"] or state.can_guide()
	if field.cage.visible:
		$Pixie.position = field.cage.position
		$Pixie/WingLight.light_energy = 2.5+2*sin(seconds*2)
	elif key=="sleep":
		$Pixie.position = Vector3(912,100.3,477)
	elif $Pixie.visible:
		$Pixie/WingLight.light_energy = .7
		var anchor = player.position
		var pos = anchor+player.basis*Vector3(.62,1.4,-1.35)
		if guiding and not chapter_done:
			if key=="camp" and player.position.y<45 and here().distance_to(point())<48:
				route.clear()
			if key=="camp" and route and here().distance_to(route[0])<5:
				route.pop_front()
			var next = route[0] if key=="camp" and route else point()
			pos = field.at(here().move_toward(next,5))+Vector3.UP*1.35
			$Trail.show()
			$Trail.draw_segment(anchor+Vector3.UP*.45,pos,seconds)
		$Pixie.position = pos+Vector3.UP*.075*sin(seconds*3)
		$Pixie.rotation.y = player.rotation.y
