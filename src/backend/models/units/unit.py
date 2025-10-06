import uuid
from dataclasses import dataclass, field
from src.backend.models.common.geometry.position import Position
from src.backend.models.common.geometry.nautical_miles import NauticalMiles
from src.backend.models.units import UnitType
from src.backend.models.units.unit_states import UnitState

@dataclass
class Unit:
    # Core identity
    unit_id: uuid.UUID = field(default_factory=uuid.uuid4)
    name: str
    hull_number: str
    unit_type: UnitType
    faction: str
    
    # Physical state
    current_position: Position
    target_destination: Position
    current_speed_knots: NauticalMiles
    max_speed_knots: NauticalMiles
    
    # Combat capabilities
    current_health: float
    max_health: float
    base_weapon_damage: float
    optimal_weapon_range: NauticalMiles
    
    # Operational state
    operational_status: UnitState
    crew_status: str  # e.g., 'surviving', 'rescued', 'captured'
    
    # Detection capabilities
    visual_detection_range: NauticalMiles
    detection_success_rate: float
    
    # Resources
    current_fuel: float
    max_fuel: float
    
    # Navigation state
    movement_bearing_degrees: float
    is_currently_moving: bool
    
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