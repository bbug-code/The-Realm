extends SceneTree

const DEFINITIONS := [
	"res://characters/definitions/player.tres",
	"res://companions/evangeline/evangeline.tres",
	"res://quests/chapter_01.tres",
	"res://quests/tutorial.tres",
	"res://quests/follow_trail.tres",
	"res://dialogue/pledge.tres",
	"res://world/definitions/realm.tres",
	"res://romance/evangeline.tres"
]


func _initialize() -> void:
	for path in DEFINITIONS:
		if load(path) == null:
			push_error("Could not load %s" % path)
			quit(1)
			return
	var realm = load("res://world/definitions/realm.tres")
	var tutorial = load("res://quests/tutorial.tres")
	var follow = load("res://quests/follow_trail.tres")
	var pledge = load("res://dialogue/pledge.tres")
	var towns := {}
	for area in realm.territories:
		if realm.territories[area].size() != 2:
			quit(1)
			return
		for town in realm.territories[area]:
			towns[town] = true
	var valid: bool = realm.territories.size() == 4 and towns.size() == 8
	valid = valid and not towns.has(realm.castle_id) and towns.has("mossford")
	valid = valid and pledge.lines.size() == 5 and pledge.speaker_id == "evangeline"
	valid = valid and tutorial.objective_by_id("pledge").get("dialogue_id") == pledge.id
	valid = valid and follow.prerequisites.has(tutorial.id)
	valid = valid and towns.has(follow.objective_by_id("reach_mossford").get("target_id"))
	if not valid:
		push_error("Check world, tutorial and pledge references.")
	else:
		print("World and story definitions passed.")
	quit(0 if valid else 1)
