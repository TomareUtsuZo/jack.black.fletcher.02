from __future__ import annotations

from src.backend.models.common.geometry.nautical_miles import NauticalMiles
from src.backend.models.common.geometry import bearing_between


def do_movement(unit: "Unit", time_delta_hours: float) -> None:
    """Advance a unit's movement based on its current state.

    Expects Position coordinates in degrees and speed in knots (NM/hour).
    """
    if not unit.is_currently_moving:
        return
    if unit.target_destination is None or unit.current_position is None:
        return
    if unit.current_speed_knots.value <= 0:
        return

    remaining_distance_nm = unit.current_position.distance_to(unit.target_destination)
    distance_to_move_nm = unit.current_speed_knots.value * time_delta_hours

    if distance_to_move_nm >= remaining_distance_nm.value:
        unit.current_position = unit.target_destination
        unit.target_destination = None
        unit.is_currently_moving = False
        unit.movement_bearing_degrees = 0.0
        return

    bearing_to_destination = bearing_between(unit.current_position, unit.target_destination)
    unit.current_position = unit.current_position.move(
        bearing_to_destination,
        NauticalMiles(distance_to_move_nm),
    )
    unit.movement_bearing_degrees = bearing_to_destination.value


