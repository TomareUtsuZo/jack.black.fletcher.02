# Project Rebuild Guide: Naval Warfare Simulation

This guide provides a structured approach to rebuilding the naval warfare simulation project from scratch. It maintains the proven architecture while starting with a clean slate for improved implementation.

## Project Overview

**Black Jack Fletcher** is a turn-based naval warfare simulation featuring:
- Naval units (destroyers, cruisers, battleships, carriers)
- Real-time position tracking with nautical miles
- Day/night cycle affecting detection
- Fuel consumption and resource management
- Combat with range-based damage calculations
- Unit lifecycle (operating → sinking → sunk)

## Core Architecture

### Directory Structure
```
src/
├── backend/
│   ├── app.py                    # Flask web server
│   ├── models/
│   │   ├── common/              # Shared utilities
│   │   │   ├── geometry/        # Position, Bearing, NauticalMiles
│   │   │   └── time/           # GameTime, DayNightCycle
│   │   ├── game/               # Game orchestration
│   │   │   ├── scenarios/      # Test scenarios
│   │   │   ├── unit_manager.py # Unit lifecycle management
│   │   │   └── time_controller.py # Time progression
│   │   └── units/              # Naval unit system
│   │       ├── unit.py         # Core Unit class
│   │       ├── unit_interface.py # Unit contract
│   │       └── types/          # UnitType enum
│   └── services/               # Business logic
│       ├── game_service.py     # Game operations
│       └── unit_factory.py     # Unit creation
└── frontend/                   # React/TypeScript UI
```

## Implementation Phases

### Phase 1: Core Infrastructure

#### 1.1 Geometry System (`src/backend/models/common/geometry/`)
Create fundamental spatial classes:

**Position** - Represents latitude/longitude coordinates
- `x: float, y: float` (game units: 1 unit = 1 nautical mile)
- `distance_to(other: Position) -> NauticalMiles`

**NauticalMiles** - Distance wrapper with validation
- `value: float` property
- Arithmetic operations (+, -, *, /)
- String formatting ("15.5 nm")

**Bearing** - Compass direction in degrees
- `degrees: float` (0-360)
- Conversion utilities (degrees ↔ radians)

#### 1.2 Time System (`src/backend/models/common/time/`)
Implement time progression and environmental effects:

**GameTime** - Simulation time representation
- Static `default_start_time()` method
- Time arithmetic and comparison

**DayNightCycle** - Environmental detection modifier
- `get_detection_range(time: GameTime, base_range: NauticalMiles) -> NauticalMiles`
- Sunrise/sunset calculations based on latitude

#### 1.3 Unit Types (`src/backend/models/units/types/`)
Define naval unit classifications:

**UnitType** enum with:
- DESTROYER, CRUISER, BATTLESHIP, CARRIER
- FIGHTER, TORPEDO_BOMBER, DIVE_BOMBER
- TRANSPORT, BASE

### Phase 2: Core Unit System

#### 2.1 Unit Interface (`src/backend/models/units/unit_interface.py`)
Define the Unit contract:

```python
class UnitInterface(ABC):
    def advance_time(self, delta_hours: float) -> None: ...
    def take_damage(self, amount: float) -> None: ...
    def is_operational(self) -> bool: ...
    def can_use_weapons(self) -> bool: ...
    def get_status(self) -> dict: ...
```

#### 2.2 Unit Attributes (`src/backend/models/units/unit_attributes.py`)
Create a dataclass for unit properties:

```python
@dataclass
class UnitAttributes:
    # Identity
    unit_id: UUID
    name: str
    hull_number: str
    unit_type: UnitType
    faction: str

    # Physical state
    current_position: Position
    target_destination: Optional[Position]
    current_speed_knots: NauticalMiles
    max_speed_knots: NauticalMiles

    # Combat
    current_health: float
    max_health: float
    base_weapon_damage: float
    optimal_weapon_range: NauticalMiles

    # Detection
    visual_detection_range: NauticalMiles
    detection_success_rate: float

    # Resources
    current_fuel: float
    max_fuel: float
```

#### 2.3 Unit States (`src/backend/models/units/unit_states.py`)
Define operational states:

```python
class UnitState(Enum):
    OPERATING = "operating"
    SINKING = "sinking"
    SUNK = "sunk"
```

#### 2.4 Core Unit Class (`src/backend/models/units/unit.py`)
Implement the main Unit class with self-documenting methods:

```python
class Unit:
    def __init__(self, attributes: UnitAttributes, game_state_manager):
        self.attributes = attributes
        self.operational_status = UnitState.OPERATING
        self.crew_status = "surviving"
        self._game_state_manager = game_state_manager

    # Core lifecycle
    def advance_simulation_time(self, time_delta_hours: float) -> None:
        if self.is_operational():
            self.update_position_over_time(time_delta_hours)
        self.detect_nearby_units_and_attack()

    # Movement system
    def update_position_over_time(self, time_delta_hours: float) -> None:
        if not self.has_destination() or self.current_speed_knots.value == 0:
            return

        distance_to_move = self.current_speed_knots * time_delta_hours
        if self.will_reach_destination(distance_to_move):
            self.arrive_at_destination()
            return

        dx, dy = self.calculate_movement_vector(distance_to_move)
        self.attributes.current_position = Position(
            self.attributes.current_position.x + dx,
            self.attributes.current_position.y + dy
        )

    # Combat system
    def detect_nearby_units_and_attack(self) -> None:
        detected_units = self.detect_nearby_units()
        if detected_units:
            self.attack_detected_targets(detected_units)

    def attack_detected_targets(self, detected_units: List[Unit]) -> None:
        valid_targets = self.filter_valid_targets(detected_units)
        if not valid_targets:
            return

        target = self.select_best_target(valid_targets)
        damage = self.calculate_damage_against_target(target)
        self.apply_damage_to_target(target, damage)

    # State management
    def take_damage(self, damage_amount: float) -> None:
        self.attributes.current_health = max(0, self.attributes.current_health - damage_amount)
        if self.attributes.current_health <= 0 and self.operational_status == UnitState.OPERATING:
            self.become_inoperable()
```

### Phase 3: Game Orchestration

#### 3.1 Game State Manager (`src/backend/models/game_state_manager.py`)
Central game controller:

**Responsibilities:**
- Maintain list of all active units
- Advance simulation time for all units
- Handle win/lose conditions
- Coordinate between units

**Key Methods:**
- `add_unit(unit: Unit) -> None`
- `remove_unit(unit_id: UUID) -> None`
- `advance_time(delta_hours: float) -> None`
- `get_all_units() -> List[Unit]`
- `get_units_by_faction(faction: str) -> List[Unit]`

#### 3.2 Unit Manager (`src/backend/models/game/unit_manager.py`)
Unit lifecycle management:

**Responsibilities:**
- Create and configure units
- Update unit states during ticks
- Handle unit removal when destroyed
- Provide unit lookup by ID

#### 3.3 Time Controller (`src/backend/models/game/time_controller.py`)
Time progression logic:

**Responsibilities:**
- Track current game time
- Calculate time deltas
- Handle time scaling (pause/speed up/slow down)
- Synchronize with real time

### Phase 4: Scenarios and Testing

#### 4.1 Test Scenario (`src/backend/models/game/scenarios/test_scenario.py`)
Create Wake Island battle scenario:

**Setup:**
- Japanese forces: 2 carriers, 4 destroyers
- US forces: 3 carriers, 2 battleships, 6 destroyers
- Initial positions around Wake Island
- Opposing courses toward conflict

**Execution:**
- Advance time in small increments
- Log detection events, attacks, damage
- Track unit destruction and victory conditions

#### 4.2 Unit Factory (`src/backend/services/unit_factory.py`)
Factory for creating units with proper configurations:

```python
class UnitFactory:
    @staticmethod
    def create_destroyer(name: str, faction: str, position: Position) -> Unit:
        return Unit(
            attributes=UnitAttributes(
                unit_id=uuid4(),
                name=name,
                hull_number=f"DD-{random.randint(100,999)}",
                unit_type=UnitType.DESTROYER,
                faction=faction,
                current_position=position,
                # ... other destroyer-specific attributes
            ),
            game_state_manager=game_state_manager
        )
```

### Phase 5: Web Interface

#### 5.1 Flask Backend (`src/backend/app.py`)
REST API endpoints:

```python
@app.route('/api/units', methods=['GET'])
def get_units():
    return jsonify([unit.get_status() for unit in game_state_manager.get_all_units()])

@app.route('/api/tick', methods=['POST'])
def advance_time():
    delta_hours = request.json.get('delta_hours', 1.0)
    game_state_manager.advance_time(delta_hours)
    return jsonify({'status': 'success'})
```

#### 5.2 React Frontend (`src/frontend/`)
Components needed:
- UnitList - Display all units with status
- MapView - Show unit positions
- ControlPanel - Time controls, scenario selection
- UnitDetails - Individual unit information

## Implementation Priorities

### High Priority (Core Functionality)
1. Geometry system (Position, NauticalMiles, Bearing)
2. Basic Unit class with movement
3. GameStateManager with time advancement
4. Simple detection and combat
5. Test scenario execution

### Medium Priority (Polish)
1. Day/night cycle effects
2. Fuel consumption
3. Detailed damage calculations
4. Unit state transitions (sinking/sunk)
5. REST API endpoints

### Low Priority (Enhancements)
1. React frontend
2. Scenario configuration files
3. Advanced AI behaviors
4. Multiple weapon types
5. Weather effects

## Testing Strategy

### Unit Tests
- Geometry calculations (distance, bearing)
- Unit movement and position updates
- Combat damage calculations
- State transitions (operating → sinking → sunk)

### Integration Tests
- Full scenario execution
- Time advancement synchronization
- Multi-unit interactions
- Win/lose condition detection

### End-to-End Tests
- REST API functionality
- Frontend data display
- Scenario completion workflows

## Key Design Principles

1. **Self-Documenting Code**: Use descriptive variable/method names
2. **Single Responsibility**: Each class/method has one clear purpose
3. **Dependency Injection**: Pass dependencies explicitly (no globals)
4. **Immutable State**: Use dataclasses for attributes, avoid direct mutation
5. **Clear Interfaces**: Define contracts with abstract base classes
6. **Test-Driven**: Write tests alongside implementation
7. **Incremental Progress**: Build working features end-to-end before adding complexity

## Success Criteria

- [ ] Can create units with proper attributes
- [ ] Units move toward destinations over time
- [ ] Units detect and attack enemy units
- [ ] Damage reduces health and causes sinking
- [ ] Test scenario runs to completion with logging
- [ ] REST API serves unit data
- [ ] Basic frontend displays unit positions

Start with Phase 1 and build incrementally. Each phase should result in a working, testable system before moving to the next.
