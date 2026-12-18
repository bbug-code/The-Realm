extends Resource

@export var id: String = ""
@export var speaker_id: String = ""
## Text stays visible until advanced. Cues identify wordless sounds or silence.
@export var lines: Array[Dictionary] = []
## Dispatch once after the player acknowledges the final line.
@export var completion_event: String = ""
