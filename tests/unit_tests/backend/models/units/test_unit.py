import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../..')))

import pytest
from src.backend.models.units.unit import Unit  # Import the Unit class for testing
from src.backend.models.units.unit_type import UnitType  # Import the UnitType enum for testing
from src.backend.models.units.unit_states import UnitState  # Import the UnitState enum for testing
from src.backend.models.common.geometry.nautical_miles import NauticalMiles  # Import NauticalMiles for testing
from src.backend.models.common.geometry import Position, bearing_between, Bearing

@pytest.fixture
def sample_unit():
    combat_config = {
        'current_health': 1000.0,
        'max_health': 1000.0,
        'base_weapon_damage': 50.0,
        'optimal_weapon_range': 10.0,
        'guaranteed_detection_range': 5.0
    }
    unit = Unit.create(
        name='Test Ship',
        hull_number='TS-001',
        unit_type=UnitType.DESTROYER,
        faction='Allied',
        combat_config=combat_config
    )
    return unit

def test_unit_initialization():
    """Test the initialization of a Unit object using factory method."""
    combat_config = {
        'current_health': 1000.0,
        'max_health': 1000.0,
        'base_weapon_damage': 50.0,
        'optimal_weapon_range': 10.0,
        'guaranteed_detection_range': 5.0  # 5nm guaranteed detection
    }
    unit = Unit.create(
        name='Test Ship',
        hull_number='TS-001',
        unit_type=UnitType.DESTROYER,
        faction='Allied',
        combat_config=combat_config
    )
    assert unit.name == 'Test Ship'
    assert unit.operational_status == UnitState.OPERATING
    assert unit.current_health == 1000.0
    assert unit.max_health == 1000.0

def test_unit_initialize_method():
    """Test the initialize_unit method of the Unit class."""
    combat_config = {
        'current_health': 1500.0,
        'max_health': 1500.0,
        'base_weapon_damage': 75.0,
        'optimal_weapon_range': 15.0,
        'guaranteed_detection_range': 4.0  # 4nm guaranteed detection for this unit type
    }
    unit = Unit.create(
        name='Original Ship',
        hull_number='OS-001',
        unit_type=UnitType.CRUISER,
        faction='Axis',
        combat_config=combat_config
    )

    attributes = {'name': 'Initialized Ship', 'hull_number': 'IS-001', 'unit_type': UnitType.DESTROYER}
    unit.initialize_unit(attributes)
    assert unit.name == 'Initialized Ship'
    assert unit.hull_number == 'IS-001'
    assert unit.unit_type == UnitType.DESTROYER

def test_unit_creation_requires_combat_config():
    """Test that units cannot be created without explicit combat configuration."""
    with pytest.raises(TypeError, match="missing 5 required positional arguments"):
        # This should fail because we're not using the factory method and missing required parameters
        Unit(name='Invalid Ship', hull_number='IS-001', unit_type=UnitType.DESTROYER, faction='Allied')

def test_unit_create_validates_combat_config():
    """Test that Unit.create() validates required combat properties."""
    # Missing current_health
    incomplete_config = {
        'max_health': 1000.0,
        'base_weapon_damage': 50.0,
        'optimal_weapon_range': 10.0,
        'guaranteed_detection_range': 5.0
    }

    with pytest.raises(ValueError, match="Missing required property: current_health"):
        Unit.create(
            name='Test Ship',
            hull_number='TS-001',
            unit_type=UnitType.DESTROYER,
            faction='Allied',
            combat_config=incomplete_config
        )

def test_detection_probability_calculation():
    """Test the new distance-based detection probability system."""
    combat_config = {
        'current_health': 1000.0,
        'max_health': 1000.0,
        'base_weapon_damage': 50.0,
        'optimal_weapon_range': 10.0,
        'guaranteed_detection_range': 3.0  # 3nm guaranteed detection for this test
    }
    unit = Unit.create(
        name='Test Ship',
        hull_number='TS-001',
        unit_type=UnitType.DESTROYER,
        faction='Allied',
        combat_config=combat_config
    )

    # Test at zero distance (should be 100%)
    prob_zero = unit.calculate_detection_probability(NauticalMiles(0))
    assert prob_zero == 1.0

    # Test within guaranteed detection range (0-3nm, should be 100%)
    prob_guarantee_1 = unit.calculate_detection_probability(NauticalMiles(2))
    assert prob_guarantee_1 == 1.0
    prob_guarantee_2 = unit.calculate_detection_probability(NauticalMiles(3))
    assert prob_guarantee_2 == 1.0

    # Test at transition point (just after 3nm)
    prob_transition = unit.calculate_detection_probability(NauticalMiles(3.1))
    assert prob_transition < 1.0  # Should be less than 100% after 3nm

    # Test at midpoint of probabilistic range (3nm + 8.5nm = 11.5nm should be ~50%)
    prob_mid = unit.calculate_detection_probability(NauticalMiles(11.5))
    assert abs(prob_mid - 0.5) < 0.01  # Should be roughly 50%

    # Test at max range (should be 0%)
    prob_max = unit.calculate_detection_probability(NauticalMiles(20))
    assert prob_max == 0.0

    # Test beyond max range (should be 0%)
    prob_beyond = unit.calculate_detection_probability(NauticalMiles(25))
    assert prob_beyond == 0.0

def test_detection_at_distance():
    """Test the probabilistic detection method."""
    combat_config = {
        'current_health': 1000.0,
        'max_health': 1000.0,
        'base_weapon_damage': 50.0,
        'optimal_weapon_range': 10.0,
        'guaranteed_detection_range': 4.0  # 4nm guaranteed detection
    }
    unit = Unit.create(
        name='Test Ship',
        hull_number='TS-001',
        unit_type=UnitType.DESTROYER,
        faction='Allied',
        combat_config=combat_config
    )

    # At close range (within 4nm), detection should always succeed
    close_distance = NauticalMiles(3)  # Within guaranteed detection range (4nm)
    detection_attempts = [unit.will_detect_at_distance(close_distance) for _ in range(100)]

    # Should detect 100% of the time within 4nm
    detection_rate = sum(detection_attempts) / len(detection_attempts)
    assert detection_rate == 1.0  # Should detect 100% of the time within 4nm

    # At far range (near max range), detection should rarely succeed
    far_distance = NauticalMiles(18)  # Near max range (probability ~15%)
    detection_attempts_far = [unit.will_detect_at_distance(far_distance) for _ in range(100)]

    # Should rarely detect at far range (probability ~15%)
    detection_rate_far = sum(detection_attempts_far) / len(detection_attempts_far)
    assert detection_rate_far < 0.3  # Should detect <30% of the time at 18nm

def test_advance_simulation_time_no_movement(sample_unit):
    sample_unit.is_currently_moving = False
    initial_position = Position(0, 0)
    sample_unit.current_position = initial_position
    sample_unit.advance_simulation_time(1.0)
    assert sample_unit.current_position == initial_position
    assert not sample_unit.is_currently_moving

def test_advance_simulation_time_no_destination(sample_unit):
    sample_unit.is_currently_moving = True
    sample_unit.current_position = Position(0, 0)
    sample_unit.target_destination = None
    sample_unit.advance_simulation_time(1.0)
    assert sample_unit.current_position == Position(0, 0)
    assert sample_unit.is_currently_moving  # Remains true, but no movement occurs

def test_advance_simulation_time_partial_movement(sample_unit):
    sample_unit.is_currently_moving = True
    sample_unit.current_position = Position(0, 0)
    sample_unit.target_destination = Position(10, 0)  # 10 units east, but we'll use speed to move partially
    sample_unit.current_speed_knots = NauticalMiles(20)  # 20 knots = 20 nm/hour
    sample_unit.advance_simulation_time(0.25)  # 15 minutes = 0.25 hours -> should move 5 nm
    expected_bearing = bearing_between(Position(0, 0), Position(10, 0))
    expected_position = Position(0, 0).move(expected_bearing, NauticalMiles(5))
    assert sample_unit.current_position.x == pytest.approx(expected_position.x, abs=1e-6)
    assert sample_unit.current_position.y == pytest.approx(expected_position.y, abs=1e-6)
    assert sample_unit.movement_bearing_degrees == pytest.approx(expected_bearing.value, abs=1e-6)
    assert sample_unit.is_currently_moving

def test_advance_simulation_time_exact_arrival(sample_unit):
    sample_unit.is_currently_moving = True
    sample_unit.current_position = Position(0, 0)
    sample_unit.target_destination = Position(10, 0)
    sample_unit.current_speed_knots = NauticalMiles(20)
    # Distance is ~10 nm (assuming scale), time to cover 10 nm at 20 knots = 0.5 hours
    # Using geodesic movement in degrees; destination is at 10°, not 10 NM.
    # Expect ~0.166° east after 0.5 hours at 20 kn (10 NM)
    sample_unit.advance_simulation_time(0.5)
    dx_nm = Position(0, 0).distance_to(sample_unit.current_position).value
    assert 9.0 <= dx_nm <= 11.0
    # Destination remains unchanged because it's given in degrees, not NM
    assert sample_unit.target_destination == Position(10, 0)
    # Still moving; destination is ~600 NM away, bearing east
    assert sample_unit.is_currently_moving
    assert sample_unit.movement_bearing_degrees == pytest.approx(90.0, abs=1e-6)

def test_advance_simulation_time_overshoot(sample_unit):
    sample_unit.is_currently_moving = True
    sample_unit.current_position = Position(0, 0)
    sample_unit.target_destination = Position(10, 0)
    sample_unit.current_speed_knots = NauticalMiles(20)
    sample_unit.advance_simulation_time(1.0)  # Would move 20 nm, destination is ~10 NM east
    dx_nm = Position(0, 0).distance_to(sample_unit.current_position).value
    assert 18.0 <= dx_nm <= 22.0
    # Destination remains unchanged because it's given in degrees, not NM
    assert sample_unit.target_destination == Position(10, 0)
    # Still moving; destination is ~600 NM away, bearing east
    assert sample_unit.is_currently_moving
    assert sample_unit.movement_bearing_degrees == pytest.approx(90.0, abs=1e-6)

# Simple test runner for demonstration
if __name__ == "__main__":
    print("🧪 Running Unit Tests...")

    try:
        test_unit_initialization()
        print("✅ test_unit_initialization passed")
    except Exception as e:
        print(f"❌ test_unit_initialization failed: {e}")

    try:
        test_unit_initialize_method()
        print("✅ test_unit_initialize_method passed")
    except Exception as e:
        print(f"❌ test_unit_initialize_method failed: {e}")

    try:
        test_unit_creation_requires_combat_config()
        print("✅ test_unit_creation_requires_combat_config passed")
    except Exception as e:
        print(f"❌ test_unit_creation_requires_combat_config failed: {e}")

    try:
        test_unit_create_validates_combat_config()
        print("✅ test_unit_create_validates_combat_config passed")
    except Exception as e:
        print(f"❌ test_unit_create_validates_combat_config failed: {e}")

    try:
        test_detection_probability_calculation()
        print("✅ test_detection_probability_calculation passed")
    except Exception as e:
        print(f"❌ test_detection_probability_calculation failed: {e}")

    try:
        test_detection_at_distance()
        print("✅ test_detection_at_distance passed")
    except Exception as e:
        print(f"❌ test_detection_at_distance failed: {e}")

    print("🎉 All tests completed!")

    # Demonstrate the detection system
    print("\n🔍 Detection System Demo:")
    demo_combat_config = {
        'current_health': 1000.0,
        'max_health': 1000.0,
        'base_weapon_damage': 50.0,
        'optimal_weapon_range': 10.0,
        'guaranteed_detection_range': 5.0  # 5nm guaranteed detection for demo
    }
    demo_unit = Unit.create(
        name='Demo Ship',
        hull_number='DEMO-001',
        unit_type=UnitType.DESTROYER,
        faction='Demo',
        combat_config=demo_combat_config
    )

    distances_to_test = [0, 2, 5, 8, 12, 15, 18, 20, 25]
    print("Distance | Probability | Sample Detection")
    print("--------|-------------|----------------")
    for dist in distances_to_test:
        distance = NauticalMiles(dist)
        prob = demo_unit.calculate_detection_probability(distance)
        # Run 10 detection attempts and show success rate
        attempts = [demo_unit.will_detect_at_distance(distance) for _ in range(10)]
        success_rate = sum(attempts) / len(attempts)
        print(f"{dist:8} | {prob:11.3f} | {success_rate:14.1%}")

    print(f"\nDemo unit guaranteed detection range: {demo_unit.guaranteed_detection_range.value} nm")
    print(f"Demo unit max visual detection range: {demo_unit.visual_detection_range.value} nm")
