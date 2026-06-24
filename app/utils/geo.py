"""Geographic distance helpers.

Implements the haversine great-circle distance — the shortest distance over the
earth's surface between two latitude/longitude points. Implemented directly
(rather than pulling in a geo library) so the maths is explicit and the project
stays dependency-light.
"""

from math import asin, cos, radians, sin, sqrt

# Mean radius of the Earth in kilometres (IUGG value).
EARTH_RADIUS_KM = 6371.0088


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return the great-circle distance in kilometres between two points.

    Args:
        lat1, lon1: Latitude/longitude of the first point in decimal degrees.
        lat2, lon2: Latitude/longitude of the second point in decimal degrees.

    Returns:
        Distance between the two points in kilometres.
    """

    # Convert degrees to radians before applying trigonometric functions.
    lat1_r, lon1_r, lat2_r, lon2_r = map(radians, (lat1, lon1, lat2, lon2))

    d_lat = lat2_r - lat1_r
    d_lon = lon2_r - lon1_r

    # Haversine formula.
    a = sin(d_lat / 2) ** 2 + cos(lat1_r) * cos(lat2_r) * sin(d_lon / 2) ** 2
    c = 2 * asin(sqrt(a))

    return EARTH_RADIUS_KM * c
