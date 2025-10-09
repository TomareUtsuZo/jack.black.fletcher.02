import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../..')))

import pytest
from src.backend.models.units.unit import Unit  # Import the Unit class for testing
from src.backend.models.units.unit_type import UnitType  # Import the UnitType enum for testing
from src.backend.models.units.unit_states import UnitState  # Import the UnitState enum for testing

def test_unit_initialization():
    """Test the initialization of a Unit object."""
    unit = Unit(name='Test Ship', hull_number='TS-001', unit_type=UnitType.DESTROYER, faction='Allied')
    assert unit.name == 'Test Ship'
    assert unit.operational_status == UnitState.OPERATING

def test_unit_initialize_method():
    """Test the initialize_unit method of the Unit class."""
    unit = Unit(name='Original Ship', hull_number='OS-001', unit_type=UnitType.CRUISER, faction='Axis')  # Default initialization with specific values
    attributes = {'name': 'Initialized Ship', 'hull_number': 'IS-001', 'unit_type': UnitType.DESTROYER}
    unit.initialize_unit(attributes)
    assert unit.name == 'Initialized Ship'
    assert unit.hull_number == 'IS-001'
    assert unit.unit_type == UnitType.DESTROYER
