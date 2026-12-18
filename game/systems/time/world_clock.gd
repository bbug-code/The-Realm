extends RefCounted

const SECONDS_PER_HOUR := 60.0
var elapsed := 0.0


func tick(hour: int, delta: float) -> int:
	elapsed += delta
	var steps := floori(elapsed / SECONDS_PER_HOUR)
	elapsed -= steps * SECONDS_PER_HOUR
	return (hour + steps) % 24


func daylight(hour: int) -> float:
	return clampf(sin((hour - 6.0) * PI / 12.0), 0.0, 1.0)
