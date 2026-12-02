import os
import time
import threading
import requests
from functools import lru_cache

GEOCODER_URL = os.getenv(
    "GEOCODER_URL",
    "https://nominatim.openstreetmap.org/search"
)

ROUTER_URL = os.getenv(
    "ROUTER_URL",
    "https://router.project-osrm.org/route/v1/driving"
)

HEADERS = {
    "User-Agent": "SmartRegion-Sachsen-Anhalt-Logistics-Prototype/1.0",
    "Accept": "application/json"
}

_geocode_lock = threading.Lock()
_last_request = 0.0


def get_json(url, params, service):
    try:
        response = requests.get(
            url,
            params=params,
            headers=HEADERS,
            timeout=30
        )

        print(
            f"[ROUTING] {service}: "
            f"HTTP {response.status_code}, "
            f"Content-Type: {response.headers.get('Content-Type')}",
            flush=True
        )

        response.raise_for_status()

    except requests.RequestException as exc:
        raise RuntimeError(
            f"{service} is temporarily unavailable. "
            "Please try again later."
        ) from exc

    try:
        return response.json()

    except ValueError as exc:
        raise RuntimeError(
            f"{service} returned an invalid response. "
            "Please try again later."
        ) from exc


def geocode(place):
    place = place.strip()

    if not place:
        raise ValueError("Place cannot be empty.")

    with _geocode_lock:
        return _geocode_cached(place.casefold())


@lru_cache(maxsize=512)
def _geocode_cached(place):
    global _last_request

    delay = 1.1 - (time.monotonic() - _last_request)

    if delay > 0:
        time.sleep(delay)

    try:
        results = get_json(
            GEOCODER_URL,
            {
                "q": place,
                "format": "jsonv2",
                "limit": 1
            },
            "Geocoding service"
        )
    finally:
        _last_request = time.monotonic()

    if not isinstance(results, list):
        raise RuntimeError("Invalid geocoding response.")

    if not results:
        raise ValueError(f"Location not found: {place}")

    result = results[0]

    return {
        "name": result.get("display_name", place),
        "lat": float(result["lat"]),
        "lon": float(result["lon"])
    }


def calculate_route(origin, destination):
    start = geocode(origin)
    end = geocode(destination)

    coordinates = (
        f"{start['lon']},{start['lat']};"
        f"{end['lon']},{end['lat']}"
    )

    data = get_json(
        f"{ROUTER_URL}/{coordinates}",
        {
            "overview": "full",
            "geometries": "geojson",
            "steps": "false"
        },
        "Routing service"
    )

    if data.get("code") != "Ok" or not data.get("routes"):
        raise RuntimeError(
            "No driving route could be calculated."
        )

    route = data["routes"][0]

    return {
        "origin": start,
        "destination": end,
        "requested_origin": origin,
        "requested_destination": destination,
        "distance_km": round(route["distance"] / 1000, 1),
        "duration_min": round(route["duration"] / 60),
        "route_points": [
            {"lat": point[1], "lon": point[0]}
            for point in route["geometry"]["coordinates"]
        ]
    }
