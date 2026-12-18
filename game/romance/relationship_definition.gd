extends Resource

## Each character has a separate score and story flags in the save.
@export var character_id: String = ""
@export var starting_score: int = 0
@export var friendship_events: PackedStringArray = PackedStringArray()
## Unset until a character is explicitly designed with a romance path.
@export var romance_quest_id: String = ""
