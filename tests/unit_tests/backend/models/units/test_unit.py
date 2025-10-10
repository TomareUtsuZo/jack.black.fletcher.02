import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../..')))

import pytest
from src.backend.models.units.unit import Unit  # Import the Unit class for testing
from src.backend.models.units.unit_type import UnitType  # Import the UnitType enum for testing
from src.backend.models.units.unit_states import UnitState  # Import the UnitState enum for testing

def test_unit_initialization():
    """Test the initialization of a Unit object using factory method."""
    combat_config = {
        'current_health': 1000.0,
        'max_health': 1000.0,
        'base_weapon_damage': 50.0,
        'optimal_weapon_range': 10.0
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
        'optimal_weapon_range': 15.0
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
    with pytest.raises(ValueError, match="Units must be created using Unit.create"):
        # This should fail because we're not using the factory method
        Unit(name='Invalid Ship', hull_number='IS-001', unit_type=UnitType.DESTROYER, faction='Allied')

def test_unit_create_validates_combat_config():
    """Test that Unit.create() validates required combat properties."""
    # Missing current_health
    incomplete_config = {
        'max_health': 1000.0,
        'base_weapon_damage': 50.0,
        'optimal_weapon_range': 10.0
    }

    with pytest.raises(ValueError, match="Missing required combat property: current_health"):
        Unit.create(
            name='Test Ship',
            hull_number='TS-001',
            unit_type=UnitType.DESTROYER,
            faction='Allied',
            combat_config=incomplete_config
        )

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

    print("🎉 All tests completed!")
