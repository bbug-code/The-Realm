extends Resource

## Immutable quest content. The current objective ID lives in RealmState.
@export var id: String = ""
@export var title_key: String = ""
@export var prerequisites: PackedStringArray = PackedStringArray()
## Ordered objectives use id and text_key, with optional dialogue_id or target_id.
@export var objectives: Array[Dictionary] = []

func objective_by_id(objective_id: String) -> Dictionary:
	for objective in objectives:
		if objective.get("id", "") == objective_id:
			return objective
	return {}
