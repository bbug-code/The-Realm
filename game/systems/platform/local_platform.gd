extends RefCounted
## Optional storefront integrations can implement the same operations later.
## Offline play never depends on platform initialization.

func is_available() -> bool:
	return false


func unlock_achievement(_id: StringName) -> void:
	pass
