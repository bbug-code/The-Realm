extends SceneTree
## Run from game/ with godot --headless --script res://tests/state_test.gd

const RealmState = preload("res://systems/state/realm_state.gd")
const SaveStore = preload("res://systems/saves/save_store.gd")

var _failed: bool = false


func _initialize() -> void:
	var path := "user://state_test_%d_%d" % [OS.get_process_id(), Time.get_ticks_usec()]
	if DirAccess.make_dir_absolute(path) != OK:
		push_error("Could not create isolated test directory.")
		quit(1)
		return
	_test_state(path)
	for name in [SaveStore.PRIMARY, SaveStore.BACKUP, SaveStore.TEMP]:
		var target := path.path_join(name)
		if FileAccess.file_exists(target):
			_expect(DirAccess.remove_absolute(target) == OK, "Remove test slot")
	_expect(DirAccess.remove_absolute(path) == OK, "Remove test directory")
	if not _failed:
		print("State and save tests passed.")
	quit(1 if _failed else 0)


func _test_state(path: String) -> void:
	var store := SaveStore.new(path)
	var state := RealmState.new()
	_expect(store.load_state(state) == ERR_FILE_NOT_FOUND, "Empty slot")
	_expect(not state.can_guide() and not state.pledge(), "No early pledge")
	_expect(state.rescue() and not state.rescue(), "Exactly one rescue")
	_expect(not state.can_guide(), "No guidance until pledge")
	_expect(state.discover("cell_1") and not state.discover("cell_1"), "Discover once")
	state.hour = 20
	state.hour_elapsed = 27.5
	state.position = Vector3(-3.5, 0, 2.25)
	state.appearance["hair"] = "brown"
	state.relationships["test_npc"] = 4
	state.story_flags["met_npc"] = true
	_expect(store.save_state(state) == OK, "Save before pledge")
	_expect(state.pledge() and not state.pledge(), "Exactly one pledge")
	_expect(state.can_guide() and state.tracked_quest.is_empty(), "Unlock on pledge")
	state.tracked_quest = "follow_trail"
	state.quest_stages["follow_trail"] = "reach_mossford"
	_expect(store.save_state(state) == OK, "Save after pledge")

	var loaded := RealmState.new()
	_expect(store.load_state(loaded) == OK, "Read save")
	_expect(loaded.can_guide() and loaded.tracked_quest == "follow_trail", "Keep progress")
	_expect(loaded.hour == 20 and loaded.hour_elapsed == 27.5 and loaded.position == state.position, "Time and position")
	_expect(loaded.discoveries.has("cell_1"), "Exploration")
	_expect(loaded.appearance.get("hair") == "brown", "Appearance")
	_expect(loaded.relationships.get("test_npc") == 4, "Relationship")
	_expect(loaded.story_flags.has("met_npc"), "Story flag")

	var invalid := loaded.snapshot()
	invalid["hour"] = 24
	_expect(loaded.restore(invalid) == ERR_FILE_CORRUPT and loaded.hour == 20, "Invalid time")
	invalid["version"] = 999
	_expect(loaded.restore(invalid) == ERR_FILE_UNRECOGNIZED, "Unknown save version")

	var primary := path.path_join(SaveStore.PRIMARY)
	var broken := FileAccess.open(primary, FileAccess.WRITE)
	if broken == null:
		_expect(false, "Open test slot")
		return
	broken.store_string("{")
	broken.close()
	_expect(store.load_state(loaded) == OK, "Recover from malformed file")
	_expect(loaded.evangeline_status == "rescued" and not loaded.can_guide(), "Backup")
	_expect(store.save_state(state) == OK, "Write after recovery")
	_expect(DirAccess.remove_absolute(primary) == OK, "Simulate interrupted rotation")
	_expect(store.load_state(loaded) == OK and not loaded.can_guide(), "Preserve backup")


func _expect(condition: bool, label: String) -> void:
	if not condition:
		_failed = true
		push_error(label)
