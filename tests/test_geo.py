"""Unit tests for the haversine distance helper."""

import pytest

from app.utils.geo import haversine_km


def test_same_point_is_zero() -> None:
    """Distance from a point to itself is zero."""

    assert haversine_km(37.7749, -122.4194, 37.7749, -122.4194) == pytest.approx(0.0)


def test_known_distance_sf_to_nyc() -> None:
    """SF -> NYC is roughly 4130 km; allow a small tolerance."""

    distance = haversine_km(37.7749, -122.4194, 40.7128, -74.0060)
    assert distance == pytest.approx(4130, abs=30)


def test_symmetry() -> None:
    """Distance A->B equals B->A."""

    a = haversine_km(51.5074, -0.1278, 48.8566, 2.3522)   # London -> Paris
    b = haversine_km(48.8566, 2.3522, 51.5074, -0.1278)
    assert a == pytest.approx(b)
