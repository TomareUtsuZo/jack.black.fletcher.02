import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../..')))

import math
import pytest

from src.backend.models.common.geometry.position import Position
from src.backend.models.common.geometry.nautical_miles import NauticalMiles
from src.backend.models.common.time.game_time import GameTime
from datetime import datetime, timezone

from src.backend.models.common.weather import (
    WeatherState,
    StaticPattern,
    SinusoidalPattern,
    WeatherZone,
    WeatherSystem,
)


def _gt(dt: datetime | None = None) -> GameTime:
    return GameTime(dt or datetime(1941, 12, 8, 12, 0, tzinfo=timezone.utc))


def test_weather_state_and_static_pattern_clamping():
    state = WeatherState("storm", -0.5)
    assert state.base_visibility_factor == 0.0

    pattern = StaticPattern(1.5)
    assert pattern.factor == 1.0


def test_weather_zone_local_factor_center_and_edge_linear():
    center = Position(0.0, 0.0)
    radius = NauticalMiles(10.0)
    state = WeatherState("mist", 0.6)
    pattern = StaticPattern(0.5)
    zone = WeatherZone(center=center, radius=radius, state=state, pattern=pattern, falloff="linear")

    # At center: effect equals zone factor (state * pattern)
    zf = state.base_visibility_factor * pattern.factor
    assert zone.local_factor(center, _gt()) == pytest.approx(zf, abs=1e-6)

    # At edge: no effect => factor 1.0
    edge = Position(10.0 / 60.0, 0.0)  # ~10 NM east
    assert zone.local_factor(edge, _gt()) == pytest.approx(1.0, abs=1e-6)


def test_weather_system_min_combination_overlapping_zones():
    ws = WeatherSystem()
    center = Position(0.0, 0.0)
    radius = NauticalMiles(20.0)
    # Two zones with different visibility factors; same center ensures full overlap at center
    zone_a = WeatherZone(center, radius, WeatherState("haze", 0.8), StaticPattern(0.9))  # 0.72
    zone_b = WeatherZone(center, radius, WeatherState("fog", 0.5), StaticPattern(0.6))   # 0.30
    ws.add_zone(zone_a)
    ws.add_zone(zone_b)

    factor = ws.get_visibility_factor(center, _gt())
    assert factor == pytest.approx(0.30, abs=1e-6)


def test_sinusoidal_pattern_bounds():
    pattern = SinusoidalPattern(period_hours=24.0, min_factor=0.2, max_factor=0.7)
    for hour in range(0, 48, 3):
        t = _gt(datetime(1941, 12, 8, hour % 24, tzinfo=timezone.utc))
        f = pattern.factor_at(t)
        assert 0.2 - 1e-9 <= f <= 0.7 + 1e-9


def test_weather_system_no_zones_returns_one():
    ws = WeatherSystem()
    factor = ws.get_visibility_factor(Position(0.0, 0.0), _gt())
    assert factor == 1.0


