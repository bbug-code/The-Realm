extends Resource

## Authored options for the player creator. Save selected IDs separately.
@export var id: String = ""
@export var identity_fields: PackedStringArray = PackedStringArray()
## Keep playable ancestry choices empty until the creator decides eligibility.
@export var playable_ancestries: PackedStringArray = PackedStringArray()
## Sample swatches and mesh variant IDs for the first local fitting test.
@export var appearance_options: Dictionary = {}
