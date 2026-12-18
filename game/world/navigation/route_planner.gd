extends RefCounted
## Long routes connect exits. Only query a navigation map after synchronization.
var roads := AStar3D.new()


func section_route(start: int, goal: int) -> PackedVector3Array:
	if not roads.has_point(start) or not roads.has_point(goal):
		return PackedVector3Array()
	return roads.get_point_path(start, goal)


func walkable_path(map: RID, start: Vector3, goal: Vector3) -> PackedVector3Array:
	if not map.is_valid() or NavigationServer3D.map_get_iteration_id(map) == 0:
		return PackedVector3Array()
	var route := NavigationServer3D.map_get_path(map, start, goal, true)
	if route.is_empty() or route[-1].distance_to(goal) > 1.0:
		return PackedVector3Array()
	return route
