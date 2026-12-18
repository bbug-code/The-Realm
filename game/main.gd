extends Node3D
## Local integration scene. All geometry, timings and destinations are test fixtures.

const State = preload("res://systems/state/realm_state.gd")
const Store = preload("res://systems/saves/save_store.gd")
const Clock = preload("res://systems/time/world_clock.gd")
const Bindings = preload("res://systems/input/default_bindings.gd")
const Settings = preload("res://systems/settings/local_settings.gd")
const PLEDGE = preload("res://dialogue/pledge.tres")
const DESTINATION = preload("res://quests/follow_trail.tres")
const RESCUE := Vector3(0, 0, -6)

var state := State.new()
var store := Store.new()
var clock := Clock.new()
var guiding := false
var line_index := -1
var seconds := 0.0
var notice := ""
var notice_time := 0.0

@onready var player = $Player
@onready var field_map = $HUD/Map
@onready var goal: Vector3 = $Gate.position


func _ready() -> void:
	Bindings.install()
	var settings := Settings.new()
	if settings.read() == OK:
		settings.apply_audio()
	_update_sky()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_map") and line_index < 0:
		field_map.visible = not field_map.visible
		field_map.queue_redraw()
		player.frozen = field_map.visible
		return
	if field_map.visible:
		return
	if event.is_action_pressed("interact"):
		_interact()
	elif line_index >= 0:
		return
	elif event.is_action_pressed("toggle_guidance") and state.can_guide() and state.tracked_quest == DESTINATION.id:
		guiding = not guiding
	elif event.is_action_pressed("wait_six_hours"):
		state.hour = (state.hour + 6) % 24
		_update_sky()
	elif event.is_action_pressed("quick_save"):
		_save()
	elif event.is_action_pressed("quick_load"):
		var result := store.load_state(state)
		if result == OK:
			player.position = state.position
			guiding = false
			clock.elapsed = 0.0
			_update_sky()
		_notify("Loaded" if result == OK else error_string(result))


func _interact() -> void:
	if state.evangeline_status == "absent":
		if player.position.distance_to(RESCUE) < 2.1:
			state.rescue()
		return
	if state.evangeline_status != "rescued":
		return
	line_index += 1
	player.frozen = true
	if line_index >= PLEDGE.lines.size():
		line_index = -1
		player.frozen = false
		if state.pledge():
			state.tracked_quest = DESTINATION.id
			state.quest_stages[DESTINATION.id] = "reach_mossford"
			_save()


func _save() -> void:
	state.position = player.position
	var result := store.save_state(state)
	_notify("Saved" if result == OK else error_string(result))


func _notify(message: String) -> void:
	notice = message
	notice_time = 2.5


func _process(delta: float) -> void:
	if not field_map.visible:
		seconds += delta
		notice_time -= delta
		var next_hour := clock.tick(state.hour, delta)
		if next_hour != state.hour:
			state.hour = next_hour
			_update_sky()
		field_map.survey(player.position, state.discoveries)
		_update_fairy()
	var heading := posmod(roundi(-player.rotation_degrees.y), 360)
	var direction: String = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][floori((heading + 22.5) / 45.0) % 8]
	$HUD/Compass.text = "THE REALM     /     %02d:00     /     %s   %03d°" % [state.hour, direction, heading]
	var hint := "WASD  Walk     Arrows  Turn     V  View     M  Map     T  Time     F5 / F9  Save / Load"
	if notice_time > 0.0:
		hint = notice
	$HUD/Info.text = _objective() + "\n" + hint


func _update_fairy() -> void:
	if state.tracked_quest == DESTINATION.id and player.position.distance_to(goal) < 1.8:
		state.quest_stages[DESTINATION.id] = "complete"
		state.tracked_quest = ""
		guiding = false
		_save()
	var anchor: Vector3 = player.position
	var point := RESCUE
	if guiding:
		point = anchor.move_toward(goal, 5.0)
		$Trail.draw_segment(anchor + Vector3.UP * 0.4, point + Vector3.UP * 1.25, seconds)
	elif state.evangeline_status != "absent":
		point = anchor + player.basis * Vector3(0.85, 0, -1.5)
	$Pixie.position = point + Vector3.UP * (1.35 + 0.1 * sin(seconds * 3.0))
	$Trail.visible = guiding


func _update_sky() -> void:
	var light := clock.daylight(state.hour)
	$Sun.light_energy = 0.9 * light
	$Sky.environment.ambient_light_energy = 0.2 + 0.5 * light
	$Sky.environment.background_color = Color("111932").lerp(Color("91bfda"), light)


func _objective() -> String:
	if field_map.visible:
		return "Survey grid   /   M to return"
	if line_index >= 0:
		return "Evangeline   /   %s    [E]" % tr(PLEDGE.lines[line_index]["text_key"])
	match state.evangeline_status:
		"absent":
			return "Approach the violet light and press E to free Evangeline."
		"rescued":
			return "Press E to speak with Evangeline."
	if state.tracked_quest == DESTINATION.id:
		return "Reach the north gate   /   G turns Follow Trail %s" % ("off" if guiding else "on")
	return "Mossford   /   Test route complete"
