extends RefCounted
## One local slot. A caller can pass an isolated user:// directory for tests.

const RealmState = preload("res://systems/state/realm_state.gd")
const PRIMARY := "slot_01.json"
const BACKUP := "slot_01.bak"
const TEMP := "slot_01.tmp"

var _directory: String


func _init(directory: String = "") -> void:
	_directory = directory
	if _directory.is_empty():
		_directory = "user://dev_saves" if OS.is_debug_build() else "user://saves"


func load_state(state: RealmState) -> Error:
	var result := _read(PRIMARY, state)
	if result == ERR_FILE_NOT_FOUND or result == ERR_FILE_CORRUPT:
		if FileAccess.file_exists(_directory.path_join(BACKUP)):
			return _read(BACKUP, state)
	return result


func save_state(state: RealmState) -> Error:
	var result := DirAccess.make_dir_recursive_absolute(_directory)
	if result != OK:
		return result
	var folder := DirAccess.open(_directory)
	if folder == null:
		return DirAccess.get_open_error()
	var file := FileAccess.open(_directory.path_join(TEMP), FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify(state.snapshot(), "", true, true))
	file.flush()
	result = file.get_error()
	file.close()
	if result != OK:
		return result

	# Validate the staged file before touching either known save.
	var check := RealmState.new()
	result = _read(TEMP, check)
	if result != OK:
		return result
	if folder.file_exists(PRIMARY):
		result = _read(PRIMARY, check)
		if result == OK:
			if folder.file_exists(BACKUP):
				result = folder.remove(BACKUP)
				if result != OK:
					return result
			result = folder.rename(PRIMARY, BACKUP)
		elif result == ERR_FILE_CORRUPT:
			# Do not rotate a corrupt primary over the last good backup.
			result = folder.remove(PRIMARY)
		if result != OK:
			return result
	return folder.rename(TEMP, PRIMARY)


func _read(name: String, state: RealmState) -> Error:
	var path := _directory.path_join(name)
	if not FileAccess.file_exists(path):
		return ERR_FILE_NOT_FOUND
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return FileAccess.get_open_error()
	var document := JSON.new()
	if document.parse(file.get_as_text()) != OK or not document.data is Dictionary:
		return ERR_FILE_CORRUPT
	return state.restore(document.data)
