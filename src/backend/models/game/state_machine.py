from dataclasses import dataclass, field
from threading import Lock
from time import monotonic
from typing import Callable, List, Optional, Sequence

from src.backend.models.common.time.game_time import GameTime, GameDuration, GameTimeManager
from src.backend.models.common.time.game_scheduler import GameScheduler
from src.backend.models.game.state import GameState, GameSpeed
from src.backend.models.units.unit import Unit


@dataclass
class GameStateMachine:
    """
    Single Source of Truth (SSOT) orchestrator for game time and units.

    - Owns time progression: only this class advances time
    - Owns unit mutation: all unit updates occur inside the tick
    - Exposes read-only snapshots and explicit command surface
    """

    time_manager: GameTimeManager
    scheduler: GameScheduler
    tick_delay: float = 1.0
    _speed: GameSpeed = field(default_factory=lambda: GameSpeed(1.0))

    # State & lifecycle
    _state: GameState = field(default=GameState.PRE_GAME, init=False)
    _lock: Lock = field(default_factory=Lock, init=False)
    _last_tick_wall_time: Optional[float] = field(default=None, init=False)

    # Unit storage (read-only externally). For now, store a sequence and mutate via GSM only.
    _units: List[Unit] = field(default_factory=list, init=False)

    # Optional hooks
    _on_state_change: List[Callable[[GameState], None]] = field(default_factory=list, init=False)
    _on_tick_completed: List[Callable[[GameTime], None]] = field(default_factory=list, init=False)

    # ---- Public API (Commands) ----
    def start_game(self, start_time: Optional[GameTime] = None) -> None:
        with self._lock:
            if self._state not in (GameState.PRE_GAME, GameState.PAUSED):
                return
            if start_time is not None:
                # Replace current time safely
                self.time_manager._current_time = start_time  # time_manager is owned; direct set allowed here
            self._transition_to(GameState.RUNNING)
            self._last_tick_wall_time = monotonic()
            if not self.scheduler.is_running:
                self.scheduler.tick_delay = self.tick_delay
                self.scheduler.start(self._on_tick)

    def pause(self) -> None:
        with self._lock:
            if self._state != GameState.RUNNING:
                return
            self._transition_to(GameState.PAUSED)

    def resume(self) -> None:
        with self._lock:
            if self._state != GameState.PAUSED:
                return
            self._transition_to(GameState.RUNNING)
            self._last_tick_wall_time = monotonic()

    def complete(self) -> None:
        with self._lock:
            if self._state == GameState.COMPLETE:
                return
            self._transition_to(GameState.COMPLETE)
            if self.scheduler.is_running:
                self.scheduler.stop()

    def set_speed(self, minutes_per_second: float) -> None:
        with self._lock:
            self._speed = GameSpeed(minutes_per_second)

    # ---- Public API (Queries) ----
    def get_status(self) -> dict:
        with self._lock:
            now = self.time_manager.time_now
            return {
                "state": self._state.value,
                "minutes_per_second": self._speed.minutes_per_second,
                "tick_delay": self.tick_delay,
                "time_now": str(now),
                "unit_count": len(self._units),
            }

    def get_time_snapshot(self) -> GameTime:
        with self._lock:
            return self.time_manager.time_now

    def get_units_snapshot(self) -> Sequence[Unit]:
        with self._lock:
            return tuple(self._units)

    # ---- Internal helpers ----
    def _transition_to(self, new_state: GameState) -> None:
        self._state = new_state
        for cb in self._on_state_change:
            try:
                cb(new_state)
            except Exception:
                pass

    def _on_tick(self) -> None:
        with self._lock:
            if self._state != GameState.RUNNING:
                return

            now = monotonic()
            if self._last_tick_wall_time is None:
                self._last_tick_wall_time = now
                return

            real_elapsed_seconds = max(0.0, now - self._last_tick_wall_time)
            self._last_tick_wall_time = now

            advance_minutes = self._speed.minutes_per_second * real_elapsed_seconds
            if advance_minutes <= 0:
                return

            # Advance time via manager using minutes form
            self.time_manager.advance_time(GameDuration.from_minutes(advance_minutes))

            # Update units (placeholder hook for future systems). GSM is sole mutator.
            self._update_units_for_tick(advance_minutes)

            # Callbacks
            for cb in self._on_tick_completed:
                try:
                    cb(self.time_manager.time_now)
                except Exception:
                    pass

    def _update_units_for_tick(self, time_delta_minutes: float) -> None:
        for unit in self._units:
            unit.advance_simulation_time(time_delta_minutes / 60)

    # ---- Event registration (optional) ----
    def on_state_change(self, callback: Callable[[GameState], None]) -> None:
        with self._lock:
            self._on_state_change.append(callback)

    def on_tick_completed(self, callback: Callable[[GameTime], None]) -> None:
        with self._lock:
            self._on_tick_completed.append(callback)

