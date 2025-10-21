from dataclasses import dataclass
from enum import Enum


class GameState(Enum):
    PRE_GAME = "pre_game"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETE = "complete"


@dataclass(frozen=True)
class GameSpeed:
    """Represents the configured simulation speed in minutes per real second."""
    minutes_per_second: float

    def __post_init__(self) -> None:
        if not isinstance(self.minutes_per_second, (int, float)):
            raise TypeError("minutes_per_second must be a number")
        if self.minutes_per_second <= 0:
            raise ValueError("minutes_per_second must be greater than 0")

