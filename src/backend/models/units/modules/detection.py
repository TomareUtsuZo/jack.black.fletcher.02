from __future__ import annotations

from typing import Iterable
import random

from src.backend.models.common.geometry.nautical_miles import NauticalMiles


def calculate_detection_probability(unit: "Unit", distance: NauticalMiles) -> float:
    """Compute detection probability for a unit at a given distance.

    Detection model:
    - distance <= 0: 100%
    - 0 < distance <= guaranteed_detection_range: 100%
    - guaranteed_detection_range < distance < visual_detection_range: linear decay to 0
    - distance >= visual_detection_range: 0%
    """
    if distance <= NauticalMiles(0):
        return 1.0

    distance_nm = distance.value
    max_range = unit.visual_detection_range.value
    guaranteed_range = unit.guaranteed_detection_range.value

    if distance_nm >= max_range:
        return 0.0

    if distance_nm <= guaranteed_range:
        return 1.0

    remaining_range = max_range - guaranteed_range
    distance_from_guarantee = distance_nm - guaranteed_range

    return 1.0 - (distance_from_guarantee / remaining_range)


def will_detect_at_distance(unit: "Unit", distance: NauticalMiles) -> bool:
    """Roll a probabilistic detection outcome at the given distance."""
    probability = calculate_detection_probability(unit, distance)
    return random.random() < probability


def do_detection(unit: "Unit", other_units: Iterable["Unit"]) -> None:
    """Update unit.detected_unit_ids based on current positions of other units.

    Expects units to have positions in geographic degrees. Uses nautical miles for range.
    Units without current positions are ignored to keep the function pure and safe.
    """
    # Reset detections each tick to reflect current situational awareness
    unit.clear_detections()

    if unit.current_position is None:
        return

    for other in other_units:
        if other is unit:
            continue
        if other.current_position is None:
            continue

        distance_nm = unit.current_position.distance_to(other.current_position)
        if will_detect_at_distance(unit, distance_nm):
            unit.add_detection(other.unit_id)


