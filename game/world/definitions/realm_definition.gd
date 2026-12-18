extends Resource

## Draft geography. Place IDs are stable even if the map labels change.
@export var id: String = ""
## Each territory owns an ordered list of town IDs. The castle is independent.
@export var territories: Dictionary = {}
@export var castle_id: String = ""
## Translation keys for every territory and settlement, indexed by place ID.
@export var name_keys: Dictionary = {}
