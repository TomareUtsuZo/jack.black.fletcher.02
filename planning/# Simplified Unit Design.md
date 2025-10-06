# Simplified Unit Design

This document outlines a simplified Unit class design that removes modular complexity while maintaining clear, self-documenting variable and method names.

## Core Class Structure

```python
class Unit:
    # Core identity
    unit_id: UUID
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
    operational_status: UnitState  # OPERATING/SINKING/SUNK
    crew_status: str  # surviving/rescued/captured
    
    # Detection capabilities
    visual_detection_range: NauticalMiles
    detection_success_rate: float
    
    # Resources
    current_fuel: float
    max_fuel: float
    
    # Navigation state
    movement_bearing_degrees: float
    is_currently_moving: bool
```

## Core Methods

```python
# Lifecycle and time progression
def advance_simulation_time(self, time_delta_hours: float) -> None:
    """Move the unit forward through time by updating position and triggering behaviors"""

def initialize_unit(self, starting_attributes: dict) -> None:
    """Set up unit with initial configuration"""

# Movement and navigation
def update_position_over_time(self, time_delta_hours: float) -> None:
    """Calculate and apply movement based on current speed and time elapsed"""

def set_new_destination(self, target_position: Position) -> None:
    """Command unit to move toward specified location"""

def set_movement_speed(self, new_speed_knots: NauticalMiles) -> None:
    """Change unit's current velocity"""

def calculate_distance_to_destination(self) -> NauticalMiles:
    """Determine how far unit is from its target"""

def calculate_movement_vector(self, distance_to_move: NauticalMiles) -> tuple[float, float]:
    """Compute x,y movement components toward destination"""

def has_reached_destination(self) -> bool:
    """Check if unit has arrived at target location"""

# Detection and awareness
def detect_nearby_units(self) -> List[Unit]:
    """Find other units within detection range considering environmental factors"""

def calculate_distance_to_other_unit(self, other_unit: Unit) -> NauticalMiles:
    """Measure straight-line distance to another unit"""

def is_unit_detectable(self, other_unit: Unit, current_time: GameTime) -> bool:
    """Determine if target unit can be seen based on range, time of day, and chance"""

# Combat and damage
def attack_detected_targets(self, detected_units: List[Unit]) -> None:
    """Evaluate detected units and engage valid targets"""

def filter_valid_targets(self, detected_units: List[Unit]) -> List[Unit]:
    """Remove units that cannot be attacked (same faction, already destroyed)"""

def select_best_target(self, valid_targets: List[Unit]) -> Unit:
    """Choose most advantageous target from available options"""

def calculate_damage_against_target(self, target: Unit) -> float:
    """Compute attack effectiveness based on range and weapon characteristics"""

def apply_damage_to_target(self, target: Unit, damage_amount: float) -> None:
    """Deliver calculated damage to enemy unit"""

# State management
def take_damage(self, damage_amount: float) -> None:
    """Apply incoming damage and handle status changes"""

def become_inoperable(self) -> None:
    """Transition to sinking state when critically damaged"""

def check_if_destroyed(self) -> bool:
    """Determine if unit has been completely destroyed"""

# Resource management
def consume_fuel(self, fuel_amount: float) -> bool:
    """Use fuel for operations, return success/failure"""

def has_remaining_fuel(self) -> bool:
    """Check if unit can continue operating"""

# Operational status
def is_operational(self) -> bool:
    """Check if unit can perform active operations"""

def is_beyond_repair(self) -> bool:
    """Check if unit is completely destroyed"""

def can_receive_commands(self) -> bool:
    """Check if unit is capable of following new orders"""

# Utility and interface
def get_current_status(self) -> dict:
    """Return unit's current state for external systems"""

def update_crew_situation(self, new_status: str) -> None:
    """Change crew status (surviving/rescued/captured)"""

def assign_to_fleet(self, fleet_identifier: str) -> None:
    """Add unit to specified fleet grouping"""

def can_use_weapons(self) -> bool:
    """Check if unit has functioning weapons available"""
```

## Design Principles

This design uses:
- **Descriptive nouns** for variables (current_position, target_destination, base_weapon_damage)
- **Action verbs** for methods (calculate_distance, apply_damage, detect_nearby_units)
- **Clear prefixes** (is_, has_, can_, get_, set_, update_)
- **Specific context** (over_time, against_target, to_other_unit)
- **Boolean clarity** (is_operational, has_remaining_fuel, can_receive_commands)

The method names tell the complete story of what happens during each operation, making the code self-documenting and eliminating the need for complex modular abstractions.