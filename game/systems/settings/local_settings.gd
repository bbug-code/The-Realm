extends RefCounted

const PATH := "user://settings.cfg"
var config := ConfigFile.new()


func read() -> Error:
	if not FileAccess.file_exists(PATH):
		return OK
	return config.load(PATH)


func apply_audio() -> void:
	for index in AudioServer.get_bus_count():
		var bus := AudioServer.get_bus_name(index)
		if config.has_section_key("volume_db", bus):
			var db := float(config.get_value("volume_db", bus))
			AudioServer.set_bus_volume_db(index, clampf(db, -80.0, 6.0))


func write() -> Error:
	return config.save(PATH)
