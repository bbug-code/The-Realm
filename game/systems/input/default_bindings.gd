extends RefCounted
## Preserve actions already configured in Project Settings.

const KEYS := {
	"walk_left": KEY_A, "walk_right": KEY_D, "walk_forward": KEY_W, "walk_back": KEY_S,
	"turn_left": KEY_LEFT, "turn_right": KEY_RIGHT, "switch_camera": KEY_V,
	"interact": KEY_E, "toggle_guidance": KEY_G, "switch_view_map": KEY_TAB, "toggle_map": KEY_M,
	"pause_game": KEY_P, "quick_save": KEY_F5, "quick_load": KEY_F9, "wait_six_hours": KEY_T
}
const BUTTONS := {
	"switch_camera": JOY_BUTTON_RIGHT_STICK, "interact": JOY_BUTTON_A,
	"toggle_guidance": JOY_BUTTON_DPAD_UP, "toggle_map": JOY_BUTTON_BACK
}


static func install() -> void:
	for action in KEYS:
		if InputMap.has_action(action):
			continue
		InputMap.add_action(action)
		var key := InputEventKey.new()
		key.physical_keycode = KEYS[action]
		InputMap.action_add_event(action, key)
		if BUTTONS.has(action):
			var button := InputEventJoypadButton.new()
			button.button_index = BUTTONS[action]
			InputMap.action_add_event(action, button)
