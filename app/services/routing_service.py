import requests


GEOCODER_URL = "https://nominatim.openstreetmap.org/search"
ROUTER_URL = "https://router.project-osrm.org/route/v1/driving"

HEADERS = {
    "User-Agent":
        "SmartRegion-Sachsen-Anhalt-Logistics-Prototype/1.0"
}


def geocode(place: str):
    place = place.strip()

    if not place:
        raise ValueError("Place cannot be empty.")

    response = requests.get(
        GEOCODER_URL,
        params={
            "q": place,
            "format": "jsonv2",
            "limit": 1,
            "countrycodes": "de",
        },
        headers=HEADERS,
        timeout=15,
    )

    response.raise_for_status()
    results = response.json()

    if not results:
        raise ValueError(
            f"Location not found: {place}"
        )

    result = results[0]

    return {
        "name": result.get("display_name", place),
        "lat": float(result["lat"]),
        "lon": float(result["lon"]),
    }


def calculate_route(origin: str, destination: str):
    start = geocode(origin)
    end = geocode(destination)

    coordinates = (
        f"{start['lon']},{start['lat']};"
        f"{end['lon']},{end['lat']}"
    )

    response = requests.get(
        f"{ROUTER_URL}/{coordinates}",
        params={
            "overview": "full",
            "geometries": "geojson",
            "steps": "false",
        },
        timeout=20,
    )

    response.raise_for_status()
    data = response.json()

    if (
        data.get("code") != "Ok"
        or not data.get("routes")
    ):
        raise RuntimeError(
            "No driving route could be calculated."
        )

    route = data["routes"][0]

    # GeoJSON is [longitude, latitude].
    route_points = [
        {
            "lat": point[1],
            "lon": point[0],
        }
        for point
        in route["geometry"]["coordinates"]
    ]

    return {
        "origin": start,
        "destination": end,
        "distance_km":
            round(route["distance"] / 1000, 1),
        "duration_min":
            round(route["duration"] / 60),
        "route_points": route_points,
    }
