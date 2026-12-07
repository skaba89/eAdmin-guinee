import pytest

from app.services.gis_coordinates import GeographicPoint


def test_geojson_longitude_first():
    assert GeographicPoint(-13.7, 9.5).as_geojson() == {
        "type": "Point", "coordinates": [-13.7, 9.5],
    }


@pytest.mark.parametrize("lon,lat", [
    (181, 9), (-181, 9), (0, 91), (0, -91),
    (float("nan"), 9), (0, float("inf")), (True, 9), ("1", 9),
])
def test_invalid_coordinates(lon, lat):
    with pytest.raises(ValueError):
        GeographicPoint(lon, lat)
