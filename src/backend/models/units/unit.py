import uuid
from dataclasses import dataclass, field
from src.backend.models.common.geometry.position import Position
from src.backend.models.common.geometry.nautical_miles import NauticalMiles
from .unit_type import UnitType
from .unit_states import UnitState

@dataclass
class Unit:
    # Core identity
    name: str
    hull_number: str
    unit_type: UnitType
    faction: str
    unit_id: uuid.UUID = field(default_factory=uuid.uuid4)
    
    # Physical state
    current_position: Position = None  # type: ignore
    target_destination: Position = None  # type: ignore
    current_speed_knots: NauticalMiles = NauticalMiles(0)
    max_speed_knots: NauticalMiles = NauticalMiles(30)

    # Combat capabilities
    current_health: float = 100.0
    max_health: float = 100.0
    base_weapon_damage: float = 50.0
    optimal_weapon_range: NauticalMiles = NauticalMiles(10)

    # Operational state
    operational_status: UnitState = UnitState.OPERATING
    crew_status: str = 'surviving'  # e.g., 'surviving', 'rescued', 'captured'

    # Detection capabilities
    visual_detection_range: NauticalMiles = NauticalMiles(20)
    detection_success_rate: float = 0.8

    # Resources
    current_fuel: float = 100.0
    max_fuel: float = 100.0

    # Navigation state
    movement_bearing_degrees: float = 0.0
    is_currently_moving: bool = False
    
    def advance_simulation_time(self, time_delta_hours: float) -> None:
        """Move the unit forward through time by updating position and triggering behaviors"""
        # Placeholder for actual implementation
        pass  # We'll expand this later as we implement more features 

    def initialize_unit(self, starting_attributes: dict) -> None:
        """Set up unit with initial configuration"""
        # Placeholder for actual implementation; this will set attributes from the dictionary
        if starting_attributes:
            for key, value in starting_attributes.items():
                if hasattr(self, key):
                    setattr(self, key, value)  # We'll refine this as needed 