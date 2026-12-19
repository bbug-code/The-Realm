extends RefCounted
## Values shared by loaded regions. Keep temporary paths and UI toggles out of saves.

const Clock = preload("res://systems/time/world_clock.gd")
const SCHEMA_VERSION := 1

var hour: int = 8
var hour_elapsed := 0.0
var location_id: String = "aurenfall"
var position: Vector3 = Vector3.ZERO
var appearance: Dictionary = {}
var evangeline_status: String = "absent"
var tracked_quest: String = "tutorial"
var quest_stages: Dictionary = {"tutorial": "rescue"}
var discoveries: Dictionary = {}
var relationships: Dictionary = {}
var story_flags: Dictionary = {}


func rescue() -> bool:
	if evangeline_status != "absent":
		return false
	evangeline_status = "rescued"
	quest_stages["tutorial"] = "pledge"
	return true


func pledge() -> bool:
	if evangeline_status != "rescued":
		return false
	evangeline_status = "pledged"
	quest_stages["tutorial"] = "complete"
	if tracked_quest == "tutorial":
		tracked_quest = ""
	return true


func can_guide() -> bool:
	return evangeline_status == "pledged"


func discover(id: String) -> bool:
	if id.is_empty() or discoveries.has(id):
		return false
	discoveries[id] = true
	return true


func snapshot() -> Dictionary:
	return {
		"version": SCHEMA_VERSION,
		"hour": hour,
		"hour_elapsed": hour_elapsed,
		"location_id": location_id,
		"position": [position.x, position.y, position.z],
		"appearance": appearance,
		"evangeline_status": evangeline_status,
		"tracked_quest": tracked_quest,
		"quest_stages": quest_stages,
		"discoveries": discoveries,
		"relationships": relationships,
		"story_flags": story_flags,
	}.duplicate(true)


func restore(data: Dictionary) -> Error:
	# Validate the entire record before changing live state. JSON parses numbers as floats.
	if not _is_number(data.get("version")):
		return ERR_FILE_CORRUPT
	if data.version != SCHEMA_VERSION:
		return ERR_FILE_UNRECOGNIZED
	for key in ["appearance", "quest_stages", "discoveries", "relationships", "story_flags"]:
		if not data.get(key) is Dictionary:
			return ERR_FILE_CORRUPT
	for key in ["location_id", "tracked_quest", "evangeline_status"]:
		if not data.get(key) is String:
			return ERR_FILE_CORRUPT
	if data.location_id.is_empty() or not _is_number(data.get("hour")):
		return ERR_FILE_CORRUPT
	if data.hour < 0 or data.hour >= 24 or data.hour != int(data.hour):
		return ERR_FILE_CORRUPT
	var elapsed = data.get("hour_elapsed", 0.0)
	if not _is_number(elapsed) or elapsed < 0 or elapsed >= Clock.SECONDS_PER_HOUR:
		return ERR_FILE_CORRUPT
	if not data.get("position") is Array or data.position.size() != 3:
		return ERR_FILE_CORRUPT
	for component in data.position:
		if not _is_number(component):
			return ERR_FILE_CORRUPT
	var point := Vector3(data.position[0], data.position[1], data.position[2])
	if not point.is_finite():
		return ERR_FILE_CORRUPT
	var stages := {"absent": "rescue", "rescued": "pledge", "pledged": "complete"}
	if not stages.has(data.evangeline_status):
		return ERR_FILE_CORRUPT
	if data.quest_stages.get("tutorial") != stages[data.evangeline_status]:
		return ERR_FILE_CORRUPT
	hour = int(data.hour)
	hour_elapsed = float(elapsed)
	location_id = data.location_id
	position = point
	appearance = data.appearance.duplicate(true)
	evangeline_status = data.evangeline_status
	tracked_quest = data.tracked_quest
	quest_stages = data.quest_stages.duplicate(true)
	discoveries = data.discoveries.duplicate(true)
	relationships = data.relationships.duplicate(true)
	story_flags = data.story_flags.duplicate(true)
	return OK


static func _is_number(value: Variant) -> bool:
	return (value is float or value is int) and is_finite(float(value))
