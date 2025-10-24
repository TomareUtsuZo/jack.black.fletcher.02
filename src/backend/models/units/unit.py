import uuid
from dataclasses import dataclass, field
from typing import Set
from src.backend.models.common.geometry.position import Position
from src.backend.models.common.geometry.nautical_miles import NauticalMiles
from src.backend.models.common.geometry import bearing_between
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

    # Detection capabilities (required - no defaults)
    guaranteed_detection_range: NauticalMiles  # 100% detection probability within this range

    # Core identity with defaults
    unit_id: uuid.UUID = field(default_factory=uuid.uuid4)

    # Physical state (optional with defaults)
    current_position: Position = None  # type: ignore
    target_destination: Position = None  # type: ignore
    current_speed_knots: NauticalMiles = NauticalMiles(0)
    max_speed_knots: NauticalMiles = NauticalMiles(0)

    # Operational state (optional with defaults)
    operational_status: UnitState = UnitState.OPERATING
    crew_status: str = 'surviving'  # e.g., 'surviving', 'rescued', 'captured'

    # Detection capabilities (optional with defaults)
    visual_detection_range: NauticalMiles = NauticalMiles(20)

    # Resources (optional with defaults)
    current_fuel: float = 100.0
    max_fuel: float = 100.0

    # Navigation state (optional with defaults)
    movement_bearing_degrees: float = 0.0
    is_currently_moving: bool = False

    # Detection state (computed each tick)
    detected_unit_ids: Set[uuid.UUID] = field(default_factory=set)

    def calculate_detection_probability(self, distance: NauticalMiles) -> float:
        """
        Calculate detection probability based on distance from observer.

        On clear sunny day conditions:
        - 0 to guaranteed_detection_range: 100% detection probability
        - guaranteed_detection_range to visual_detection_range: Linear decay from 100% to 0%
        - Beyond visual_detection_range: 0% detection probability

        Args:
            distance: Distance from observer in nautical miles

        Returns:
            Detection probability as a float between 0.0 and 1.0
        """
        if distance <= NauticalMiles(0):
            return 1.0  # 100% detection at zero distance or negative (error case)

        distance_nm = distance.value
        max_range = self.visual_detection_range.value
        guaranteed_range = self.guaranteed_detection_range.value

        if distance_nm >= max_range:
            return 0.0  # 0% detection at or beyond maximum range

        if distance_nm <= guaranteed_range:
            return 1.0  # 100% detection within guaranteed range

        # Linear decay between guaranteed range and max_range
        # At guaranteed range: 100%, at max_range: 0%
        remaining_range = max_range - guaranteed_range
        distance_from_guarantee = distance_nm - guaranteed_range

        return 1.0 - (distance_from_guarantee / remaining_range)

    def will_detect_at_distance(self, distance: NauticalMiles) -> bool:
        """
        Determine if unit will detect another unit at given distance.

        This method uses the detection probability and can be extended
        to include random chance and environmental factors.

        Args:
            distance: Distance to target in nautical miles

        Returns:
            True if detection occurs, False otherwise
        """
        import random
        probability = self.calculate_detection_probability(distance)
        return random.random() < probability

    def __post_init__(self) -> None:
        """Validate that required combat properties are properly set."""
        # This prevents creating units without explicit combat configuration
        # Check if combat properties are set (not relying on defaults)
        if (self.current_health == 0 or self.max_health == 0 or
            self.base_weapon_damage == 0 or self.optimal_weapon_range.value == 0):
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
            combat_config: Dictionary with required combat and detection properties:
                - current_health: float
                - max_health: float
                - base_weapon_damage: float
                - optimal_weapon_range: float (will be converted to NauticalMiles)
                - guaranteed_detection_range: float (will be converted to NauticalMiles)

        Returns:
            A new Unit instance with validated combat configuration

        Raises:
            ValueError: If required combat properties are missing or invalid
        """
        # Validate required combat and detection properties
        required_keys = ['current_health', 'max_health', 'base_weapon_damage', 'optimal_weapon_range', 'guaranteed_detection_range']
        for key in required_keys:
            if key not in combat_config:
                raise ValueError(f"Missing required property: {key}")

        # Create unit with explicit configuration
        unit = cls(
            name=name,
            hull_number=hull_number,
            unit_type=unit_type,
            faction=faction,
            current_health=combat_config['current_health'],
            max_health=combat_config['max_health'],
            base_weapon_damage=combat_config['base_weapon_damage'],
            optimal_weapon_range=NauticalMiles(combat_config['optimal_weapon_range']),
            guaranteed_detection_range=NauticalMiles(combat_config['guaranteed_detection_range']),
            # unit_id will use default_factory, other fields use defaults
        )
        return unit

    def advance_simulation_time(self, time_delta_hours: float) -> None:
        """Move the unit forward through time by updating position and triggering behaviors"""
        if not self.is_currently_moving or self.target_destination is None or self.current_position is None:
            return

        remaining_distance = self.current_position.distance_to(self.target_destination)

        distance_to_move = self.current_speed_knots.value * time_delta_hours

        if distance_to_move >= remaining_distance.value:
            self.current_position = self.target_destination
            self.target_destination = None
            self.is_currently_moving = False
            self.movement_bearing_degrees = 0.0
        else:
            bearing = bearing_between(self.current_position, self.target_destination)
            self.current_position = self.current_position.move(bearing, NauticalMiles(distance_to_move))
            self.movement_bearing_degrees = bearing.value

    def initialize_unit(self, starting_attributes: dict) -> None:
        """Set up unit with initial configuration"""
        # Placeholder for actual implementation; this will set attributes from the dictionary
        if starting_attributes:
            for key, value in starting_attributes.items():
                if hasattr(self, key):
                    setattr(self, key, value)  # We'll refine this as needed 

    # --- Detection helpers ---
    def clear_detections(self) -> None:
        """Clear the set of currently detected unit IDs."""
        self.detected_unit_ids.clear()

    def add_detection(self, other_unit_id: uuid.UUID) -> None:
        """Record detection of another unit by its UUID."""
        self.detected_unit_ids.add(other_unit_id)

    def remove_detection(self, other_unit_id: uuid.UUID) -> None:
        """Remove a previously recorded detection if present."""
        self.detected_unit_ids.discard(other_unit_id)