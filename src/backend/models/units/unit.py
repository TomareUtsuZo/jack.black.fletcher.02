import uuid
from dataclasses import dataclass, field
from src.backend.models.common.geometry.position import Position
from src.backend.models.common.geometry.nautical_miles import NauticalMiles
from .unit_type import UnitType
from .unit_states import UnitState

@dataclass
class Unit:
    # Core identity (required)
    name: str
    hull_number: str
    unit_type: UnitType
    faction: str

    # Combat capabilities (required - no defaults)
    current_health: float
    max_health: float
    base_weapon_damage: float
    optimal_weapon_range: NauticalMiles

    # Core identity with defaults
    unit_id: uuid.UUID = field(default_factory=uuid.uuid4)

    # Physical state (optional with defaults)
    current_position: Position = None  # type: ignore
    target_destination: Position = None  # type: ignore
    current_speed_knots: NauticalMiles = NauticalMiles(0)
    max_speed_knots: NauticalMiles = NauticalMiles(30)

    # Operational state (optional with defaults)
    operational_status: UnitState = UnitState.OPERATING
    crew_status: str = 'surviving'  # e.g., 'surviving', 'rescued', 'captured'

    # Detection capabilities (optional with defaults)
    visual_detection_range: NauticalMiles = NauticalMiles(20)
    detection_success_rate: float = 0.8

    # Resources (optional with defaults)
    current_fuel: float = 100.0
    max_fuel: float = 100.0

    # Navigation state (optional with defaults)
    movement_bearing_degrees: float = 0.0
    is_currently_moving: bool = False

    def __post_init__(self) -> None:
        """Validate that required combat properties are properly set."""
        # This prevents creating units without explicit combat configuration
        if not hasattr(self, '_combat_initialized'):
            raise ValueError(
                "Units must be created using Unit.create() with explicit combat configuration"
            )

    @classmethod
    def create(cls, name: str, hull_number: str, unit_type: UnitType, faction: str,
               combat_config: dict) -> "Unit":
        """
        Create a unit with properly configured combat properties.

        Args:
            name: Unit name
            hull_number: Unique hull/identification number
            unit_type: Type of unit (ship, submarine, etc.)
            faction: Which side the unit belongs to
            combat_config: Dictionary with required combat properties:
                - current_health: float
                - max_health: float
                - base_weapon_damage: float
                - optimal_weapon_range: float (will be converted to NauticalMiles)

        Returns:
            A new Unit instance with validated combat configuration

        Raises:
            ValueError: If required combat properties are missing or invalid
        """
        # Validate required combat properties
        required_keys = ['current_health', 'max_health', 'base_weapon_damage', 'optimal_weapon_range']
        for key in required_keys:
            if key not in combat_config:
                raise ValueError(f"Missing required combat property: {key}")

        # Create unit with explicit combat configuration
        unit = cls(
            name=name,
            hull_number=hull_number,
            unit_type=unit_type,
            faction=faction,
            current_health=combat_config['current_health'],
            max_health=combat_config['max_health'],
            base_weapon_damage=combat_config['base_weapon_damage'],
            optimal_weapon_range=NauticalMiles(combat_config['optimal_weapon_range']),
            # unit_id will use default_factory, other fields use defaults
        )
        # Mark as properly initialized
        unit._combat_initialized = True
        return unit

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