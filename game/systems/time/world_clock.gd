extends RefCounted

const SECONDS_PER_HOUR := 60.0
var elapsed := 0.0


func tick(hour: int, delta: float) -> int:
	elapsed += delta
	var steps := floori(elapsed / SECONDS_PER_HOUR)
	elapsed -= steps * SECONDS_PER_HOUR
	return (hour + steps) % 24


func daylight(hour: int) -> float:
	var time := hour + elapsed / SECONDS_PER_HOUR
	return clampf(sin((time - 6.0) * PI / 12.0), 0.0, 1.0)


func minute() -> int:
	return floori(elapsed * 60.0 / SECONDS_PER_HOUR)
