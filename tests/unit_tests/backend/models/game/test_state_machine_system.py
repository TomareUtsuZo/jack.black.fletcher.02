import sys
import os
import threading
import time

import pytest

# Ensure project root is on path (consistent with other tests in this repo)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../..')))

from src.backend.models.common.geometry.position import Position
from src.backend.models.common.geometry.nautical_miles import NauticalMiles
from src.backend.models.units.unit import Unit
from src.backend.models.units.unit_type import UnitType
from src.backend.models.game.state_machine import GameStateMachine
from src.backend.models.common.time.game_time import GameTimeManager
from src.backend.models.common.time.game_scheduler import GameScheduler


def _build_unit(
    name: str,
    pos: Position,
    dest: Position | None,
    speed_knots: float,
    guaranteed_nm: float,
) -> Unit:
    combat_config = {
        'current_health': 1000.0,
        'max_health': 1000.0,
        'base_weapon_damage': 50.0,
        'optimal_weapon_range': 10.0,
        'guaranteed_detection_range': guaranteed_nm,
    }
    unit = Unit.create(
        name=name,
        hull_number=f"{name}-001",
        unit_type=UnitType.DESTROYER,
        faction='Test',
        combat_config=combat_config,
    )
    unit.current_position = pos
    unit.target_destination = dest
    unit.current_speed_knots = NauticalMiles(speed_knots)
    unit.is_currently_moving = dest is not None and speed_knots > 0
    return unit


def _wait_for_event(ev: threading.Event, timeout_sec: float, on_timeout_msg: str) -> None:
    if not ev.wait(timeout=timeout_sec):
        raise TimeoutError(on_timeout_msg)


@pytest.mark.timeout(10)
def test_gsm_scheduler_system_movement_and_detection():
    # Configure GSM with fast time progression
    time_manager = GameTimeManager()
    scheduler = GameScheduler()
    gsm = GameStateMachine(time_manager=time_manager, scheduler=scheduler, tick_delay=0.1)
    gsm.set_speed(60.0)  # 1 real second => 60 game minutes

    # Build four ships
    # Mapping: 1 degree of lon/lat ≈ 60 NM at equator (our geometry assumes scale_factor=1)
    start = Position(0.0, 0.0)
    # Ship A: eastbound toward ~10 NM east
    ship_a = _build_unit(
        name='ShipA',
        pos=start,
        dest=Position(1.0 / 6.0, 0.0),  # ≈ 10 NM east
        speed_knots=20.0,
        guaranteed_nm=6.0,  # generous to ensure some guaranteed detections
    )
    # Ship B: northbound toward ~10 NM north
    ship_b = _build_unit(
        name='ShipB',
        pos=start,
        dest=Position(0.0, 1.0 / 6.0),  # ≈ 10 NM north
        speed_knots=10.0,
        guaranteed_nm=3.0,
    )
    # Ship C: stationary at origin
    ship_c = _build_unit(
        name='ShipC',
        pos=start,
        dest=None,
        speed_knots=0.0,
        guaranteed_nm=5.0,
    )
    # Ship D: fast eastbound to arrive at ~15 NM east in 15 minutes
    ship_d = _build_unit(
        name='ShipD',
        pos=start,
        dest=Position(0.25, 0.0),  # 0.25° ≈ 15 NM
        speed_knots=60.0,  # 15 minutes at 60 kn => 15 NM => exact arrival
        guaranteed_nm=5.0,
    )

    # Install units into GSM (private access for test setup)
    gsm._units.extend([ship_a, ship_b, ship_c, ship_d])

    # Prepare synchronization via scheduler-driven ticks
    start_time = time_manager.time_now
    reached_15min = threading.Event()
    ship_d_arrived = threading.Event()

    def on_tick_completed(_):
        try:
            elapsed = (time_manager.time_now - start_time).minutes
            if elapsed >= 15.0:
                reached_15min.set()
            # Detect Ship D arrival (stopped and destination cleared)
            if not ship_d.is_currently_moving and ship_d.target_destination is None:
                ship_d_arrived.set()
        except Exception:
            # Swallow to avoid breaking scheduler thread
            pass

    gsm.on_tick_completed(on_tick_completed)

    # Start the game; scheduler begins ticking
    gsm.start_game()

    try:
        # Wait until at least 15 in-game minutes have passed
        _wait_for_event(reached_15min, timeout_sec=5.0, on_timeout_msg="Did not reach 15 in-game minutes in time")

        # Pause updates to snapshot state deterministically
        gsm.pause()

        # Movement assertions after ~15 minutes
        # Ship A: ~5 NM traveled east
        dist_a = start.distance_to(ship_a.current_position).value
        assert 4.0 <= dist_a <= 6.5
        assert ship_a.is_currently_moving  # not yet at 10 NM target

        # Ship B: ~2.5 NM traveled north
        dist_b = start.distance_to(ship_b.current_position).value
        assert 1.5 <= dist_b <= 3.5
        assert ship_b.is_currently_moving

        # Ship C: stationary
        dist_c = start.distance_to(ship_c.current_position).value
        assert dist_c == pytest.approx(0.0, abs=1e-6)
        assert not ship_c.is_currently_moving

        # Resume to allow Ship D arrival event if not already satisfied
        gsm.resume()

        # Wait for Ship D to arrive (should be immediate after ~15 minutes elapsed)
        _wait_for_event(ship_d_arrived, timeout_sec=3.0, on_timeout_msg="Ship D did not arrive as expected")

        # Pause again for stable assertions
        gsm.pause()

        # Ship D: arrived at destination, stopped
        assert ship_d.target_destination is None
        assert not ship_d.is_currently_moving
        # Position should equal intended destination
        assert ship_d.current_position == Position(0.25, 0.0)

        # Detection plausibility checks
        # A vs C: distance ≈ 5 NM; with A's guaranteed range 6 NM, detection must be 1.0
        dist_ac = ship_a.current_position.distance_to(ship_c.current_position)
        assert dist_ac.value == pytest.approx(dist_a, rel=0.2)
        assert ship_a.calculate_detection_probability(dist_ac) == 1.0

        # B vs A: mid-range (likely between guaranteed and visual), probability in (0,1)
        dist_ba = ship_b.current_position.distance_to(ship_a.current_position)
        prob_b_detects_a = ship_b.calculate_detection_probability(dist_ba)
        assert 0.0 < prob_b_detects_a < 1.0

        # Generic beyond-visual-range behavior of detection function
        assert ship_a.calculate_detection_probability(NauticalMiles(25.0)) == 0.0

    finally:
        # Ensure scheduler is stopped
        gsm.complete()


