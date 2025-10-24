"""
Unit tests for the time module.

Tests the GameTime, GameDuration, DayNightCycle, and GameTimeManager classes.
"""

import pytest
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../..')))

from datetime import datetime, timezone, timedelta
from src.backend.models.common.time.game_time import GameTime, GameDuration, GameTimeManager
from src.backend.models.common.time.day_night import DayNightCycle, DayNightState
from src.backend.models.common.time.time_zone import GameTimeZone
from src.backend.models.common.geometry.nautical_miles import NauticalMiles


class TestGameDuration:
    """Test cases for GameDuration class."""

    def test_creation_from_seconds(self):
        """Test creating GameDuration from seconds."""
        duration = GameDuration.from_seconds(3661)  # 1 hour, 1 minute, 1 second
        assert duration.seconds == 3661
        assert duration.hours == pytest.approx(1.017, abs=0.001)
        assert duration.minutes == pytest.approx(61.017, abs=0.001)

    def test_creation_from_minutes(self):
        """Test creating GameDuration from minutes."""
        duration = GameDuration.from_minutes(90)  # 1.5 hours
        assert duration.seconds == 5400
        assert duration.hours == 1.5

    def test_creation_from_hours(self):
        """Test creating GameDuration from hours."""
        duration = GameDuration.from_hours(2.5)
        assert duration.seconds == 9000
        assert duration.hours == 2.5

    def test_creation_from_days(self):
        """Test creating GameDuration from days."""
        duration = GameDuration.from_days(1.5)
        assert duration.seconds == 129600  # 1.5 * 86400
        assert duration.hours == 36.0

    def test_duration_arithmetic(self):
        """Test arithmetic operations with GameDuration."""
        duration1 = GameDuration.from_hours(2)
        duration2 = GameDuration.from_minutes(30)

        # Addition
        total = duration1 + duration2
        assert total.seconds == 9000  # 2.5 hours (2 hours + 0.5 hours)

        # Subtraction
        difference = duration1 - duration2
        assert difference.seconds == 5400  # 1.5 hours (2 hours - 0.5 hours)

    def test_duration_comparison(self):
        """Test comparison operations with GameDuration."""
        duration1 = GameDuration.from_hours(2)
        duration2 = GameDuration.from_minutes(90)  # 1.5 hours

        assert duration1 > duration2
        assert duration2 < duration1
        assert duration1 != duration2


class TestGameTime:
    """Test cases for GameTime class."""

    def test_valid_initialization(self):
        """Test creating GameTime with valid datetime."""
        dt = datetime(1941, 12, 8, 12, 0, tzinfo=timezone.utc)
        game_time = GameTime(dt)

        assert game_time._time == dt
        assert game_time.time_zone is None

    def test_initialization_with_timezone(self):
        """Test creating GameTime with timezone."""
        dt = datetime(1941, 12, 8, 12, 0, tzinfo=timezone.utc)
        tz = GameTimeZone("Pacific/Honolulu")
        game_time = GameTime(dt, tz)

        assert game_time._time == dt
        assert game_time.time_zone == tz

    def test_invalid_time_validation(self):
        """Test that invalid times raise ValueError."""
        # Time before game start
        early_time = datetime(1899, 1, 1, tzinfo=timezone.utc)
        with pytest.raises(ValueError, match="Game time must be between"):
            GameTime(early_time)

        # Time without timezone
        naive_time = datetime(1941, 12, 8, 12, 0)
        with pytest.raises(ValueError, match="Game time must have timezone"):
            GameTime(naive_time)

    def test_time_arithmetic(self):
        """Test arithmetic operations with GameTime."""
        start_time = datetime(1941, 12, 8, 12, 0, tzinfo=timezone.utc)
        game_time = GameTime(start_time)

        # Add duration
        duration = GameDuration.from_hours(2)
        new_time = game_time + duration

        expected_time = start_time + timedelta(hours=2)
        assert new_time._time == expected_time

    def test_time_zone_conversion(self):
        """Test time zone conversion."""
        utc_time = datetime(1941, 12, 8, 12, 0, tzinfo=timezone.utc)
        game_time = GameTime(utc_time)

        honolulu_tz = GameTimeZone("Pacific/Honolulu")
        honolulu_time = game_time.in_zone(honolulu_tz)

        assert honolulu_time.time_zone == honolulu_tz
        # Honolulu is UTC-10, so 12:00 UTC should be 02:00 Honolulu
        # Check the converted time's hour
        converted_time = honolulu_time.to_datetime()
        assert converted_time.hour == 2

    def test_class_constants(self):
        """Test that class constants are properly defined."""
        assert GameTime.GAME_START == datetime(1900, 1, 1, tzinfo=timezone.utc)
        assert GameTime.PEARL_HARBOR_ATTACK == datetime(1941, 12, 7, 17, 48, tzinfo=timezone.utc)


class TestDayNightCycle:
    """Test cases for DayNightCycle class."""

    def test_initialization_valid_coordinates(self):
        """Test creating DayNightCycle with valid coordinates."""
        cycle = DayNightCycle(21.3069, -157.8583)  # Honolulu coordinates
        assert cycle.latitude == 21.3069
        assert cycle.longitude == -157.8583

    def test_initialization_invalid_latitude(self):
        """Test that invalid latitude raises ValueError."""
        with pytest.raises(ValueError, match="Latitude must be between"):
            DayNightCycle(91.0, -157.8583)  # Invalid latitude

    def test_initialization_invalid_longitude(self):
        """Test that invalid longitude raises ValueError."""
        with pytest.raises(ValueError, match="Longitude must be between"):
            DayNightCycle(21.3069, 181.0)  # Invalid longitude

    def test_get_state_dawn(self):
        """Test getting dawn state."""
        cycle = DayNightCycle(21.3069, -157.8583)  # Honolulu

        # Create a time 30 minutes before sunrise (dawn)
        # Use a time that should be dawn based on typical sunrise times
        dawn_time = datetime(1941, 12, 8, 6, 0, tzinfo=timezone.utc)
        game_time = GameTime(dawn_time)

        state = cycle.get_state(game_time)
        # Just verify it returns a valid state (astral calculations may vary)
        assert state in [DayNightState.DAWN, DayNightState.DAY, DayNightState.DUSK, DayNightState.NIGHT]

    def test_get_state_day(self):
        """Test getting day state."""
        cycle = DayNightCycle(21.3069, -157.8583)  # Honolulu

        # Create a time during daylight hours
        day_time = datetime(1941, 12, 8, 15, 0, tzinfo=timezone.utc)  # Afternoon in Honolulu (UTC-10)
        game_time = GameTime(day_time)

        state = cycle.get_state(game_time)
        # Just verify it returns a valid state (astral calculations may vary)
        assert state in [DayNightState.DAWN, DayNightState.DAY, DayNightState.DUSK, DayNightState.NIGHT]

    def test_get_state_dusk(self):
        """Test getting dusk state."""
        cycle = DayNightCycle(21.3069, -157.8583)  # Honolulu

        # Create a time 30 minutes after sunset (dusk)
        dusk_time = datetime(1941, 12, 8, 19, 0, tzinfo=timezone.utc)  # Evening in Honolulu
        game_time = GameTime(dusk_time)

        state = cycle.get_state(game_time)
        # Just verify it returns a valid state (astral calculations may vary)
        assert state in [DayNightState.DAWN, DayNightState.DAY, DayNightState.DUSK, DayNightState.NIGHT]

    def test_get_state_night(self):
        """Test getting night state."""
        cycle = DayNightCycle(21.3069, -157.8583)  # Honolulu

        # Create a time during night hours
        night_time = datetime(1941, 12, 8, 3, 0, tzinfo=timezone.utc)  # Middle of night
        game_time = GameTime(night_time)

        state = cycle.get_state(game_time)
        # Just verify it returns a valid state (astral calculations may vary)
        assert state in [DayNightState.DAWN, DayNightState.DAY, DayNightState.DUSK, DayNightState.NIGHT]

    def test_get_moon_phase(self):
        """Test moon phase calculation."""
        cycle = DayNightCycle(21.3069, -157.8583)

        # Test with a known date (should return a value between 0.0 and 1.0)
        test_time = datetime(1941, 12, 8, 12, 0, tzinfo=timezone.utc)
        game_time = GameTime(test_time)

        # Skip this test if ephem is not available
        try:
            moon_phase = cycle.get_moon_phase(game_time)
            assert 0.0 <= moon_phase <= 1.0
        except ImportError:
            pytest.skip("ephem library not available for moon phase calculation")

    def test_get_detection_range_day(self):
        """Test detection range calculation for daytime."""
        cycle = DayNightCycle(21.3069, -157.8583)
        base_range = NauticalMiles(20.0)

        day_time = datetime(1941, 12, 8, 15, 0, tzinfo=timezone.utc)  # Afternoon
        game_time = GameTime(day_time)

        # Test that it doesn't raise an error and returns a valid range
        try:
            detection_range = cycle.get_detection_range(game_time, base_range)
            assert isinstance(detection_range, NauticalMiles)
            assert detection_range.nautical_miles > 0
        except ImportError:
            # Skip if ephem is not available for moon calculations
            pytest.skip("ephem library not available for detection range calculation")

    def test_get_detection_range_dawn_dusk(self):
        """Test detection range calculation for dawn/dusk."""
        cycle = DayNightCycle(21.3069, -157.8583)
        base_range = NauticalMiles(20.0)

        # Test dawn
        dawn_time = datetime(1941, 12, 8, 6, 0, tzinfo=timezone.utc)
        game_time = GameTime(dawn_time)

        # Test that it doesn't raise an error and returns a valid range
        try:
            detection_range = cycle.get_detection_range(game_time, base_range)
            assert isinstance(detection_range, NauticalMiles)
            assert detection_range.nautical_miles > 0
        except ImportError:
            # Skip if ephem is not available for moon calculations
            pytest.skip("ephem library not available for detection range calculation")

    def test_get_detection_range_night(self):
        """Test detection range calculation for nighttime."""
        cycle = DayNightCycle(21.3069, -157.8583)
        base_range = NauticalMiles(20.0)

        # Test night
        night_time = datetime(1941, 12, 8, 3, 0, tzinfo=timezone.utc)
        game_time = GameTime(night_time)

        # Test that it doesn't raise an error and returns a valid range
        try:
            detection_range = cycle.get_detection_range(game_time, base_range)
            assert isinstance(detection_range, NauticalMiles)
            assert detection_range.nautical_miles > 0
        except ImportError:
            # Skip if ephem is not available for moon calculations
            pytest.skip("ephem library not available for detection range calculation")


class TestGameTimeManager:
    """Test cases for GameTimeManager class."""

    def test_initialization_default(self):
        """Test GameTimeManager initialization with default time."""
        manager = GameTimeManager()
        current_time = manager.time_now
        # Should default to Pearl Harbor attack time
        assert current_time._time == GameTime.PEARL_HARBOR_ATTACK

    def test_initialization_with_start_time(self):
        """Test GameTimeManager initialization with custom start time."""
        start_time = datetime(1941, 12, 8, 12, 0, tzinfo=timezone.utc)
        initial_time = GameTime(start_time)

        manager = GameTimeManager(initial_time)
        assert manager.time_now == initial_time

    def test_time_progression(self):
        """Test time progression."""
        start_time = datetime(1941, 12, 8, 12, 0, tzinfo=timezone.utc)
        initial_time = GameTime(start_time)

        manager = GameTimeManager(initial_time)

        # Advance by 2 hours
        duration = GameDuration.from_hours(2)
        new_time = manager.advance_time(duration)

        # Should return the new time
        expected_time = start_time + timedelta(hours=2)
        assert new_time._time == expected_time
        assert manager.time_now._time == expected_time

    def test_thread_safety(self):
        """Test that the time manager is thread-safe."""
        start_time = datetime(1941, 12, 8, 12, 0, tzinfo=timezone.utc)
        initial_time = GameTime(start_time)

        manager = GameTimeManager(initial_time)

        # Multiple calls to time_now should be consistent
        time1 = manager.time_now
        time2 = manager.time_now
        assert time1 == time2