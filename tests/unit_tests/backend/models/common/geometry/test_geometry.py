"""
Unit tests for the geometry module.

Tests the NauticalMiles, Bearing, Position, and Vincenty calculation classes and functions.
"""

import pytest
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../..')))

import math
from src.backend.models.common.geometry.nautical_miles import NauticalMiles
from src.backend.models.common.geometry.bearing import Bearing, CardinalDirection
from src.backend.models.common.geometry.position import Position
from src.backend.models.common.geometry.vincenty import (
    calculate_vincenty_distance,
    calculate_haversine_distance,
    bearing_between,
    normalize_degrees,
    normalize_radians,
    degrees_to_radians,
    radians_to_degrees,
    calculate_reduced_latitude,
    calculate_sigma_components,
    calculate_alpha_components,
    calculate_cos_2sigma_m,
    calculate_C_term,
    calculate_new_lambda,
    calculate_distance_terms,
    calculate_delta_sigma,
    calculate_final_distance,
    calculate_initial_bearing,
    calculate_final_bearing,
    calculate_vincenty_full,
    GeoPosition,
    VincentyResult,
    ReducedLatitude,
    calculate_vincenty_direct
)


class TestNauticalMiles:
    """Test cases for NauticalMiles class."""

    def test_initialization_valid(self):
        """Test creating NauticalMiles with valid values."""
        nm = NauticalMiles(10.5)
        assert nm.value == 10.5

    def test_initialization_invalid_type(self):
        """Test that invalid types raise TypeError."""
        with pytest.raises(TypeError, match="Nautical mile value must be a number"):
            NauticalMiles("10")

    def test_initialization_negative(self):
        """Test that negative values raise ValueError."""
        with pytest.raises(ValueError, match="Nautical mile value cannot be negative"):
            NauticalMiles(-5.0)

    def test_from_meters(self):
        """Test creating NauticalMiles from meters."""
        nm = NauticalMiles.from_meters(1852.0)  # Exactly 1 nautical mile
        assert nm.value == pytest.approx(1.0, abs=1e-6)

        nm2 = NauticalMiles.from_meters(3704.0)  # 2 nautical miles
        assert nm2.value == pytest.approx(2.0, abs=1e-6)

    def test_from_meters_negative(self):
        """Test that negative meters raise ValueError."""
        with pytest.raises(ValueError, match="Meter value cannot be negative"):
            NauticalMiles.from_meters(-100)

    def test_from_kilometers(self):
        """Test creating NauticalMiles from kilometers."""
        nm = NauticalMiles.from_kilometers(1.852)  # 1 nautical mile
        assert nm.value == pytest.approx(1.0, abs=1e-6)

    def test_from_statute_miles(self):
        """Test creating NauticalMiles from statute miles."""
        nm = NauticalMiles.from_statute_miles(1.15078)  # 1 nautical mile
        assert nm.value == pytest.approx(1.0, abs=1e-6)

    def test_conversions(self):
        """Test unit conversions."""
        nm = NauticalMiles(1.0)

        assert nm.to_meters() == pytest.approx(1852.0, abs=1e-6)
        assert nm.to_kilometers() == pytest.approx(1.852, abs=1e-6)
        assert nm.to_statute_miles() == pytest.approx(1.15078, abs=1e-6)

    def test_arithmetic_addition(self):
        """Test addition of NauticalMiles."""
        nm1 = NauticalMiles(10.0)
        nm2 = NauticalMiles(5.0)
        result = nm1 + nm2

        assert result.value == 15.0
        assert isinstance(result, NauticalMiles)

    def test_arithmetic_subtraction(self):
        """Test subtraction of NauticalMiles."""
        nm1 = NauticalMiles(10.0)
        nm2 = NauticalMiles(3.0)
        result = nm1 - nm2

        assert result.value == 7.0
        assert isinstance(result, NauticalMiles)

    def test_arithmetic_multiplication(self):
        """Test multiplication by scalar."""
        nm = NauticalMiles(10.0)
        result = nm * 3

        assert result.value == 30.0
        assert isinstance(result, NauticalMiles)

    def test_arithmetic_division(self):
        """Test division by scalar."""
        nm = NauticalMiles(10.0)
        result = nm / 2

        assert result.value == 5.0
        assert isinstance(result, NauticalMiles)

    def test_arithmetic_division_by_zero(self):
        """Test division by zero raises ZeroDivisionError."""
        nm = NauticalMiles(10.0)
        with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
            nm / 0

    def test_comparison_equal(self):
        """Test equality comparison."""
        nm1 = NauticalMiles(10.0)
        nm2 = NauticalMiles(10.0)
        nm3 = NauticalMiles(10.000001)  # Very close but not exactly equal

        assert nm1 == nm2
        assert nm1 != nm3  # Should not be equal due to tolerance

    def test_comparison_less_than(self):
        """Test less than comparison."""
        nm1 = NauticalMiles(5.0)
        nm2 = NauticalMiles(10.0)

        assert nm1 < nm2
        assert not (nm2 < nm1)

    def test_comparison_less_equal(self):
        """Test less than or equal comparison."""
        nm1 = NauticalMiles(5.0)
        nm2 = NauticalMiles(10.0)
        nm3 = NauticalMiles(10.0)

        assert nm1 <= nm2
        assert nm2 <= nm3
        assert not (nm2 <= nm1)

    def test_string_representation(self):
        """Test string representations."""
        nm = NauticalMiles(10.5)
        assert str(nm) == "10.50 NM"
        assert repr(nm) == "NauticalMiles(10.5)"

    def test_constants(self):
        """Test class constants."""
        assert NauticalMiles.METERS_PER_NMILE == 1852.0
        assert NauticalMiles.STATUTE_MILES_PER_NMILE == pytest.approx(1.15078, abs=1e-6)
        assert NauticalMiles.KILOMETERS_PER_NMILE == pytest.approx(1.852, abs=1e-6)


class TestBearing:
    """Test cases for Bearing class."""

    def test_initialization_valid(self):
        """Test creating Bearing with valid degrees."""
        bearing = Bearing(45.0)
        assert bearing.degrees == 45.0
        assert bearing.radians == pytest.approx(math.pi / 4, abs=1e-6)

    def test_initialization_normalization(self):
        """Test that bearings are normalized to [0, 360)."""
        bearing = Bearing(405.0)  # 405° should become 45°
        assert bearing.degrees == 45.0

        bearing2 = Bearing(-45.0)  # -45° should become 315°
        assert bearing2.degrees == 315.0

    def test_initialization_invalid_type(self):
        """Test that invalid types raise TypeError."""
        with pytest.raises(TypeError, match="Degrees must be a number"):
            Bearing("45")

    def test_signed_degrees_property(self):
        """Test signed_degrees property returns [-180, 180)."""
        bearing1 = Bearing(45.0)
        assert bearing1.signed_degrees == 45.0

        bearing2 = Bearing(315.0)  # Should be -45° in signed representation
        assert bearing2.signed_degrees == -45.0

    def test_from_radians(self):
        """Test creating Bearing from radians."""
        bearing = Bearing.from_radians(math.pi / 4)  # π/4 radians = 45°
        assert bearing.degrees == pytest.approx(45.0, abs=1e-6)

    def test_arithmetic_addition_bearing(self):
        """Test adding two bearings."""
        bearing1 = Bearing(45.0)
        bearing2 = Bearing(90.0)
        result = bearing1 + bearing2

        assert result.degrees == 135.0

    def test_arithmetic_addition_scalar(self):
        """Test adding scalar to bearing."""
        bearing = Bearing(45.0)
        result = bearing + 90.0

        assert result.degrees == 135.0

    def test_arithmetic_subtraction_bearing(self):
        """Test subtracting two bearings."""
        bearing1 = Bearing(135.0)
        bearing2 = Bearing(45.0)
        result = bearing1 - bearing2

        assert result.degrees == 90.0

    def test_arithmetic_subtraction_scalar(self):
        """Test subtracting scalar from bearing."""
        bearing = Bearing(135.0)
        result = bearing - 45.0

        assert result.degrees == 90.0

    def test_equality(self):
        """Test bearing equality."""
        bearing1 = Bearing(45.0)
        bearing2 = Bearing(45.0)
        # Use a larger delta to avoid epsilon-equality
        bearing3 = Bearing(45.00001)

        assert bearing1 == bearing2
        assert bearing1 != bearing3

    def test_relative_to(self):
        """Test relative bearing calculation."""
        reference = Bearing(0.0)  # North
        target1 = Bearing(45.0)   # Northeast
        target2 = Bearing(315.0)  # Northwest

        # 45° from north should be +45° relative
        assert target1.relative_to(reference) == pytest.approx(45.0, abs=1e-6)

        # 315° from north should be -45° relative
        assert target2.relative_to(reference) == pytest.approx(-45.0, abs=1e-6)

    def test_reciprocal(self):
        """Test reciprocal bearing calculation."""
        bearing = Bearing(45.0)
        reciprocal = bearing.reciprocal()

        assert reciprocal.degrees == 225.0  # 45° + 180° = 225°

    def test_common_bearings(self):
        """Test common bearing constants."""
        from src.backend.models.common.geometry.bearing import NORTH, EAST, SOUTH, WEST

        assert NORTH.degrees == 0.0
        assert EAST.degrees == 90.0
        assert SOUTH.degrees == 180.0
        assert WEST.degrees == 270.0


class TestCardinalDirection:
    """Test cases for CardinalDirection enum."""

    def test_from_bearing_north(self):
        """Test converting north bearing to cardinal direction."""
        bearing = Bearing(0.0)
        direction = CardinalDirection.from_bearing(bearing)
        assert direction == CardinalDirection.N

    def test_from_bearing_northeast(self):
        """Test converting northeast bearing to cardinal direction."""
        bearing = Bearing(45.0)
        direction = CardinalDirection.from_bearing(bearing)
        assert direction == CardinalDirection.NE

    def test_to_bearing(self):
        """Test converting cardinal direction to bearing."""
        direction = CardinalDirection.N
        bearing = direction.to_bearing()
        assert bearing.degrees == 0.0

        direction2 = CardinalDirection.E
        bearing2 = direction2.to_bearing()
        assert bearing2.degrees == 90.0


class TestPosition:
    """Test cases for Position class."""

    def test_initialization(self):
        """Test creating Position."""
        pos = Position(10.0, 20.0)
        assert pos.x == 10.0
        assert pos.y == 20.0

    def test_to_tuple(self):
        """Test converting to tuple."""
        pos = Position(10.0, 20.0)
        assert pos.to_tuple() == (10.0, 20.0)

    def test_to_dict(self):
        """Test converting to dictionary."""
        pos = Position(10.0, 20.0)
        expected = {"x": 10.0, "y": 20.0}
        assert pos.to_dict() == expected

    def test_from_tuple(self):
        """Test creating from tuple."""
        pos = Position.from_tuple((15.0, 25.0))
        assert pos.x == 15.0
        assert pos.y == 25.0

    def test_from_dict(self):
        """Test creating from dictionary."""
        data = {"x": 15.0, "y": 25.0}
        pos = Position.from_dict(data)
        assert pos.x == 15.0
        assert pos.y == 25.0

    def test_distance_to(self):
        """Test distance calculation between positions."""
        # Two points 1 nautical mile apart (approximately)
        pos1 = Position(0.0, 0.0)
        pos2 = Position(0.01667, 0.0)  # 1 minute of longitude ≈ 1 NM at equator

        distance = pos1.distance_to(pos2)
        assert isinstance(distance, NauticalMiles)
        # Should be approximately 1 nautical mile
        assert 0.9 <= distance.value <= 1.1

    def test_position_move_basic(self):
        start = Position(0, 0)
        bearing = Bearing(90)  # East
        distance = NauticalMiles(10)
        new_pos = start.move(bearing, distance)
        # Position is in degrees; 10 NM ≈ 10/60 ≈ 0.1667° at equator
        assert new_pos.x == pytest.approx(10/60.0, abs=1e-3)
        assert new_pos.y == pytest.approx(0, abs=1e-3)

    def test_position_move_north(self):
        start = Position(0, 0)
        bearing = Bearing(0)  # North
        distance = NauticalMiles(10)
        new_pos = start.move(bearing, distance)
        assert new_pos.x == pytest.approx(0, abs=1e-3)
        # 10 NM ≈ 0.1667° latitude
        assert new_pos.y == pytest.approx(10/60.0, abs=1e-3)

    def test_position_move_zero_distance(self):
        start = Position(0, 0)
        bearing = Bearing(45)
        distance = NauticalMiles(0)
        new_pos = start.move(bearing, distance)
        assert new_pos == start


class TestVincentyCalculations:
    """Test cases for Vincenty distance and bearing calculations."""

    def test_normalize_degrees(self):
        """Test degree normalization."""
        assert normalize_degrees(405.0) == 45.0  # 405° → 45°
        assert normalize_degrees(-45.0) == 315.0  # -45° → 315°
        assert normalize_degrees(360.0) == 0.0   # 360° → 0°
        assert normalize_degrees(0.0) == 0.0     # 0° → 0°

    def test_normalize_radians(self):
        """Test radian normalization."""
        assert normalize_radians(math.pi * 2.5) == pytest.approx(math.pi * 0.5, abs=1e-6)  # 5π → π
        assert normalize_radians(-math.pi / 2) == pytest.approx(3 * math.pi / 2, abs=1e-6)  # -π/2 → 3π/2

    def test_degrees_to_radians(self):
        """Test degrees to radians conversion."""
        assert degrees_to_radians(180.0) == pytest.approx(math.pi, abs=1e-6)
        assert degrees_to_radians(90.0) == pytest.approx(math.pi / 2, abs=1e-6)

    def test_radians_to_degrees(self):
        """Test radians to degrees conversion."""
        assert radians_to_degrees(math.pi) == pytest.approx(180.0, abs=1e-6)
        assert radians_to_degrees(math.pi / 2) == pytest.approx(90.0, abs=1e-6)

    def test_calculate_reduced_latitude(self):
        """Test reduced latitude calculation."""
        lat_rad = math.radians(45.0)
        reduced = calculate_reduced_latitude(lat_rad)

        assert isinstance(reduced, ReducedLatitude)
        # Reduced latitude differs from geographic latitude; sanity-check values 
        assert 0.78 < reduced.U < 0.79
        assert 0.70 < reduced.sin_U < 0.71
        assert 0.707 < reduced.cos_U < 0.709

    def test_calculate_vincenty_distance_simple(self):
        """Test Vincenty distance calculation with simple case."""
        # Two points at the same location should have zero distance
        pos1 = Position(0.0, 0.0)
        pos2 = Position(0.0, 0.0)

        distance = calculate_vincenty_distance(pos1, pos2, scale_factor=1.0)
        assert distance.value == 0.0

    def test_calculate_haversine_distance(self):
        """Test haversine distance calculation."""
        # Two points 1 degree apart at equator (should be ~60 NM)
        pos1 = Position(0.0, 0.0)
        pos2 = Position(1.0, 0.0)

        distance = calculate_haversine_distance(pos1, pos2, scale_factor=1.0)
        assert isinstance(distance, NauticalMiles)
        # At equator, 1° longitude ≈ 60 NM
        assert 55.0 <= distance.value <= 65.0

    def test_bearing_between(self):
        """Test bearing calculation between positions."""
        pos1 = Position(0.0, 0.0)
        pos2 = Position(1.0, 0.0)  # 1° east

        bearing = bearing_between(pos1, pos2, scale_factor=1.0)
        assert isinstance(bearing, Bearing)
        # Should be approximately east (90°)
        assert 85.0 <= bearing.degrees <= 95.0

    def test_geoposition_creation(self):
        """Test GeoPosition creation and conversion."""
        pos = Position(10.0, 20.0)
        geo_pos = GeoPosition.from_position(pos, scale_factor=1.0)

        assert geo_pos.latitude == 20.0
        assert geo_pos.longitude == 10.0

    def test_geoposition_validation(self):
        """Test GeoPosition validation."""
        # Valid coordinates
        geo_pos = GeoPosition(45.0, -122.0)
        assert geo_pos.latitude == 45.0
        assert geo_pos.longitude == -122.0

        # Invalid latitude
        with pytest.raises(ValueError, match="Latitude must be between"):
            GeoPosition(91.0, -122.0)

        # Invalid longitude
        with pytest.raises(ValueError, match="Longitude must be between"):
            GeoPosition(45.0, 181.0)

    def test_geoposition_round_trip(self):
        """Test converting Position to GeoPosition and back."""
        original_pos = Position(10.0, 20.0)
        geo_pos = GeoPosition.from_position(original_pos, scale_factor=2.0)

        # Convert back to Position
        restored_pos = geo_pos.to_position(scale_factor=2.0)

        assert restored_pos.x == pytest.approx(original_pos.x, abs=1e-6)
        assert restored_pos.y == pytest.approx(original_pos.y, abs=1e-6)

    def test_vincenty_result_creation(self):
        """Test VincentyResult data structure."""
        distance = NauticalMiles(100.0)
        initial_bearing = Bearing(45.0)
        final_bearing = Bearing(225.0)

        result = VincentyResult(distance, initial_bearing, final_bearing)

        assert result.distance == distance
        assert result.initial_bearing == initial_bearing
        assert result.final_bearing == final_bearing

    def test_calculate_vincenty_full(self):
        """Test full Vincenty calculation."""
        geo_pos1 = GeoPosition(45.0, -122.0)
        geo_pos2 = GeoPosition(46.0, -121.0)

        result = calculate_vincenty_full(geo_pos1, geo_pos2)

        assert isinstance(result, VincentyResult)
        assert isinstance(result.distance, NauticalMiles)
        assert isinstance(result.initial_bearing, Bearing)
        assert isinstance(result.final_bearing, Bearing)
        assert result.distance.value >= 0

    def test_calculate_vincenty_direct(self):
        start_geo = GeoPosition(0, 0)
        bearing = Bearing(90)
        distance = NauticalMiles(10)
        new_geo, final_bearing = calculate_vincenty_direct(start_geo, bearing, distance)
        # 10 NM east ≈ 0.16637° longitude at equator
        assert new_geo.longitude == pytest.approx(0.16637, abs=1e-3)
        assert new_geo.latitude == pytest.approx(0, abs=1e-6)
        # Final forward azimuth at destination should be approximately 90° for an eastward path
        assert final_bearing.value == pytest.approx(90, abs=1e-3)

    def test_calculate_vincenty_direct_180_degrees(self):
        start_geo = GeoPosition(0, 0)
        bearing = Bearing(180)  # South
        distance = NauticalMiles(10)
        new_geo, final_bearing = calculate_vincenty_direct(start_geo, bearing, distance)
        assert new_geo.longitude == pytest.approx(0, abs=1e-6)
        # 10 NM south ≈ -0.16749° latitude
        assert new_geo.latitude == pytest.approx(-0.16749, abs=1e-3)
        # Final forward azimuth at destination should be approximately 180° for a southward path
        assert final_bearing.value == pytest.approx(180, abs=1e-3)


class TestCoordinateTransformations:
    """Test coordinate transformation utilities."""

    def test_calculate_sigma_components(self):
        """Test sigma component calculations."""
        reduced_lat1 = calculate_reduced_latitude(math.radians(45.0))
        reduced_lat2 = calculate_reduced_latitude(math.radians(46.0))

        sin_sigma, cos_sigma, sigma = calculate_sigma_components(
            reduced_lat1, reduced_lat2, 0.1, 0.9
        )

        assert isinstance(sin_sigma, float)
        assert isinstance(cos_sigma, float)
        assert isinstance(sigma, float)

    def test_calculate_alpha_components(self):
        """Test alpha component calculations."""
        reduced_lat1 = calculate_reduced_latitude(math.radians(45.0))
        reduced_lat2 = calculate_reduced_latitude(math.radians(46.0))

        sin_alpha, cos_sq_alpha = calculate_alpha_components(
            reduced_lat1, reduced_lat2, 0.1, 0.5
        )

        assert isinstance(sin_alpha, float)
        assert isinstance(cos_sq_alpha, float)

    def test_calculate_cos_2sigma_m(self):
        """Test cos(2σₘ) calculation."""
        reduced_lat1 = calculate_reduced_latitude(math.radians(45.0))
        reduced_lat2 = calculate_reduced_latitude(math.radians(46.0))

        cos_2sigma_m = calculate_cos_2sigma_m(0.5, reduced_lat1, reduced_lat2, 0.8)

        assert isinstance(cos_2sigma_m, float)

    def test_calculate_C_term(self):
        """Test C term calculation."""
        C = calculate_C_term(0.8)
        assert isinstance(C, float)
        assert C > 0

    def test_calculate_distance_terms(self):
        """Test distance term calculations."""
        u_sq, A, B = calculate_distance_terms(0.8)

        assert isinstance(u_sq, float)
        assert isinstance(A, float)
        assert isinstance(B, float)

    def test_calculate_delta_sigma(self):
        """Test delta sigma calculation."""
        delta_sigma = calculate_delta_sigma(0.1, 0.5, 0.8, 0.9, 0.25)
        assert isinstance(delta_sigma, float)

    def test_calculate_final_distance(self):
        """Test final distance calculation."""
        distance = calculate_final_distance(0.1, 0.01, 1.0)
        assert isinstance(distance, NauticalMiles)
        assert distance.value >= 0

    def test_calculate_initial_bearing(self):
        """Test initial bearing calculation."""
        reduced_lat1 = calculate_reduced_latitude(math.radians(45.0))
        reduced_lat2 = calculate_reduced_latitude(math.radians(46.0))

        bearing = calculate_initial_bearing(
            reduced_lat1, reduced_lat2, 0.1, 0.9, 0.5
        )

        assert isinstance(bearing, Bearing)

    def test_calculate_final_bearing(self):
        """Test final bearing calculation."""
        reduced_lat1 = calculate_reduced_latitude(math.radians(45.0))

        bearing = calculate_final_bearing(
            reduced_lat1, 0.5, 0.8, 0.3
        )

        assert isinstance(bearing, Bearing)
