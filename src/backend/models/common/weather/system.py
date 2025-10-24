"""
Localized weather system providing visibility factors for detection.

This module defines:
- WeatherState: named state with base visibility factor (0..1)
- WeatherPattern: time-varying pattern for factor modulation
- StaticPattern, SinusoidalPattern: basic pattern implementations
- WeatherZone: circular zone with center, radius, state, and pattern
- WeatherSystem: manages zones and computes local visibility factors
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, List
import math

from src.backend.models.common.geometry.position import Position
from src.backend.models.common.geometry.nautical_miles import NauticalMiles
from src.backend.models.common.time.game_time import GameTime


@dataclass(frozen=True)
class WeatherState:
    name: str
    base_visibility_factor: float = 1.0

    def __post_init__(self) -> None:
        # Clamp to [0,1]
        clamped = max(0.0, min(1.0, float(self.base_visibility_factor)))
        object.__setattr__(self, "base_visibility_factor", clamped)


class WeatherPattern(Protocol):
    def factor_at(self, time: GameTime) -> float:
        """Return a 0..1 factor for the given time."""


@dataclass(frozen=True)
class StaticPattern:
    factor: float = 1.0

    def __post_init__(self) -> None:
        clamped = max(0.0, min(1.0, float(self.factor)))
        object.__setattr__(self, "factor", clamped)

    def factor_at(self, time: GameTime) -> float:
        return self.factor


@dataclass(frozen=True)
class SinusoidalPattern:
    period_hours: float
    min_factor: float
    max_factor: float
    phase_hours: float = 0.0

    def __post_init__(self) -> None:
        lo = max(0.0, min(1.0, float(self.min_factor)))
        hi = max(0.0, min(1.0, float(self.max_factor)))
        if hi < lo:
            lo, hi = hi, lo
        object.__setattr__(self, "min_factor", lo)
        object.__setattr__(self, "max_factor", hi)
        if self.period_hours <= 0:
            raise ValueError("period_hours must be positive")

    def factor_at(self, time: GameTime) -> float:
        # Map time to hours, apply phase, compute sinusoid in [min,max]
        hours = time.to_datetime().timestamp() / 3600.0
        omega = 2 * math.pi / self.period_hours
        offset = self.phase_hours
        s = 0.5 * (1.0 + math.sin(omega * (hours + offset)))  # 0..1
        return self.min_factor + s * (self.max_factor - self.min_factor)


@dataclass(frozen=True)
class WeatherZone:
    center: Position
    radius: NauticalMiles
    state: WeatherState
    pattern: WeatherPattern = field(default_factory=StaticPattern)
    falloff: str = "linear"  # "linear" | "smoothstep"

    def contains(self, pos: Position) -> bool:
        return self._distance_nm(pos) <= self.radius.value

    def local_factor(self, pos: Position, time: GameTime) -> float:
        # Compute radial falloff weight (1 at center -> 0 at edge)
        d_nm = self._distance_nm(pos)
        if d_nm >= self.radius.value:
            return 1.0  # outside zone, no effect
        t = 1.0 - (d_nm / max(1e-9, self.radius.value))
        if self.falloff == "smoothstep":
            t = t * t * (3 - 2 * t)

        # Zone visibility factor (0..1), combine state and pattern
        zone_factor = max(0.0, min(1.0, self.pattern.factor_at(time) * self.state.base_visibility_factor))

        # Interpolate from 1.0 (no effect) at edge to zone_factor at center
        return 1.0 - (1.0 - zone_factor) * t

    def _distance_nm(self, pos: Position) -> float:
        return self.center.distance_to(pos).value


class WeatherSystem:
    def __init__(self) -> None:
        self._zones: List[WeatherZone] = []

    def add_zone(self, zone: WeatherZone) -> None:
        self._zones.append(zone)

    def remove_zone(self, zone: WeatherZone) -> None:
        try:
            self._zones.remove(zone)
        except ValueError:
            pass

    def set_zones(self, zones: List[WeatherZone]) -> None:
        self._zones = list(zones)

    def get_visibility_factor(self, position: Position, time: GameTime) -> float:
        # Combine overlapping zones by taking the minimum factor (worst visibility dominates)
        if not self._zones:
            return 1.0
        factor = 1.0
        for zone in self._zones:
            local = zone.local_factor(position, time)
            if local < factor:
                factor = local
                if factor <= 0.0:
                    return 0.0
        return max(0.0, min(1.0, factor))


