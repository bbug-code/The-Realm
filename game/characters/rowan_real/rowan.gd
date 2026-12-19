extends "res://characters/rowan/rowan.gd"

const HairMotion = preload("res://characters/rowan_real/hair_motion.gd")


func _ready() -> void:
	super()
	var skeletons := find_children("*", "Skeleton3D", true, false)
	if not skeletons.is_empty():
		skeletons[0].add_child(HairMotion.new())
