extends CanvasLayer
const INK = preload("res://interface/map/Fondamento-Italic.ttf")
const GOLD = Color("f0c88a")
const CREAM = Color("fff1d7")
var layer_root := Control.new()
var modal := ""
var marker : Label
var dialogue : Label
var speaker : Label
var plate := Panel.new()
var hint : Label
var tracker : Label
var game

func panel(control):
	var style := StyleBoxFlat.new()
	style.bg_color = Color("101f21ef")
	style.border_color = Color("b88c54")
	style.set_border_width_all(1)
	style.set_corner_radius_all(7)
	control.add_theme_stylebox_override("panel",style)

func place(parent,control,rect):
	parent.add_child(control)
	control.position = rect.position
	control.size = rect.size
	return control

func label(parent,copy,rect,px=22,fancy=false):
	var l := Label.new()
	l.text = copy
	l.add_theme_font_size_override("font_size",px)
	l.add_theme_color_override("font_color",GOLD if fancy else CREAM)
	if fancy:
		l.add_theme_font_override("font",INK)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return place(parent,l,rect)

func button(parent,copy,rect,action):
	var b := Button.new()
	b.text = copy
	b.add_theme_font_size_override("font_size",19)
	b.add_theme_color_override("font_color",CREAM)
	b.pressed.connect(action)
	return place(parent,b,rect)

func _ready():
	game = get_parent()
	$Info.hide()
	$Compass.hide()
	place(self,plate,Rect2(112,546,1056,148))
	panel(plate)
	speaker = label(plate,"",Rect2(14,6,1028,41),28,true)
	dialogue = label(plate,"",Rect2(35,45,986,67),22)
	hint = label(plate,"",Rect2(10,111,1036,29),16)
	hint.modulate = Color("dfcaa6")
	tracker = label(self,"",Rect2(180,20,920,40),21)
	marker = label(self,"◆",Rect2(0,0,144,55),21)
	for l in [tracker,marker]:
		l.add_theme_color_override("font_outline_color",Color("182326"))
		l.add_theme_constant_override("outline_size",6)
	marker.modulate = GOLD
	place(self,layer_root,Rect2(0,0,1280,720))
	layer_root.hide()
	move_child($Map,-1)

func close():
	for child in layer_root.get_children():
		layer_root.remove_child(child)
		child.queue_free()
	modal = ""
	layer_root.hide()

func open(kind,title):
	close()
	modal = kind
	layer_root.show()
	var veil := ColorRect.new()
	veil.color = Color("0b1217b8")
	place(layer_root,veil,Rect2(0,0,1280,720))
	var page := Panel.new()
	panel(page)
	place(layer_root,page,Rect2(140,62,1000,596))
	label(page,title,Rect2(30,20,940,64),39,true)
	return page

func inventory():
	var page = open("bag","Traveler’s satchel")
	var f = game.state.story_flags
	label(page,"Health  %d / 100      ·      %d coins      ·      8 spaces" % [f.hp,f.coins],Rect2(10,94,980,34))
	var info = label(page,"Select an item to inspect or use it.",Rect2(40,395,920,75))
	for i in 8:
		var item = f.items[i]
		var b = button(page,item if item else "—",Rect2(46+(i%4)*230,156+floori(i/4.0)*115,218,102),
			func(): game.use_item(item,info))
		b.disabled = item == ""
	button(page,"Close   [I]",Rect2(385,495,230,54),game.close_menu)

func journal():
	var page = open("journal","Chapter One   ·   A Flicker of Hope")
	var y = 112
	for quest in game.quests:
		var status = game.state.quest_stages.get(quest.id,"locked")
		var tag = "Complete" if status=="complete" else ("Later" if status=="locked" else "Active")
		label(page,tr(quest.title_key)+"     ·     "+tag,Rect2(20,y,960,42),28,true)
		y += 48
		if tag=="Active":
			label(page,game.objective(),Rect2(25,y,950,46),21)
			y += 50
		if quest.id=="little_magic":
			for job in ["A Helping Hand","An Empty Snare","Forgotten Pages"]:
				label(page,("✓   " if job in game.state.story_flags.jobs else "•   ")+job,Rect2(20,y,960,34),19)
				y += 34
	button(page,"Close   [J]",Rect2(385,506,230,52),game.close_menu)

func creator():
	var page = open("creator","Your reflection")
	var appearance = game.state.appearance
	var preview := SubViewport.new()
	preview.size = Vector2i(400,420)
	preview.own_world_3d = true
	preview.transparent_bg = true
	page.add_child(preview)
	var puppet = game.player.get_node("Avatar").duplicate()
	preview.add_child(puppet)
	puppet.show()
	puppet.rotation.y = PI
	var cam := Camera3D.new()
	preview.add_child(cam)
	cam.position = Vector3(0,1,3.3)
	cam.fov = 36
	var sun := DirectionalLight3D.new()
	preview.add_child(sun)
	sun.rotation_degrees = Vector3(-25,-30,0)
	var picture := TextureRect.new()
	place(page,picture,Rect2(510,84,400,420))
	picture.texture = preview.get_texture()
	var options = preload("res://characters/definitions/player.tres").appearance_options
	var ancestry := LineEdit.new()
	ancestry.placeholder_text = "Race (optional)"
	ancestry.max_length = 32
	place(page,ancestry,Rect2(58,85,380,36))
	var y = 126
	for key in options:
		label(page,key.capitalize(),Rect2(40,y,140,34),18)
		var select := OptionButton.new()
		place(page,select,Rect2(190,y,249,35))
		for choice in options[key]:
			select.add_item(choice.capitalize())
		appearance[key] = options[key][0]
		select.item_selected.connect(func(i):
			appearance[key] = options[key][i]
			game.style_avatar(puppet))
		y += 40
	game.style_avatar(puppet)
	var entry := LineEdit.new()
	entry.placeholder_text = "Your name"
	entry.max_length = 24
	place(page,entry,Rect2(58,506,380,54))
	button(page,"Return to the river",Rect2(560,506,310,54),func():
		var chosen = entry.text.strip_edges()
		if chosen.is_empty():
			entry.grab_focus()
			return
		appearance["name"] = chosen
		appearance["race"] = ancestry.text.strip_edges()
		game.style_avatar(game.player.get_node("Avatar"))
		game.close_menu()
		game.advance())
