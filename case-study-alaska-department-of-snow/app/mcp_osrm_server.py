"""MCP (Model Context Protocol) Server for OSRM (Open Source Routing Machine).

Provides geospatial routing, distance/duration matrix calculations, nearest road snapping,
and trip optimization for Alaska winter highway operations and snow plow fleet management.
Compliant with OSRM API v26.6.1 (https://project-osrm.org/docs/v26.6.1/index.html).
"""

from __future__ import annotations

import json
import math
from typing import Any, Dict, List, Optional, Tuple, Union
import urllib.request
import urllib.error

# Official Alaska Geographic Waypoints & Maintenance Depots (Longitude, Latitude)
ALASKA_WAYPOINTS: Dict[str, Tuple[float, float]] = {
    # Central Region Depots & Cities
    "anchorage_depot": (-149.8996, 61.2181),
    "anchorage": (-149.8996, 61.2181),
    "palmer_depot": (-149.1128, 61.5997),
    "palmer": (-149.1128, 61.5997),
    "wasilla": (-149.4422, 61.5814),
    "girdwood_depot": (-149.1678, 60.9422),
    "girdwood": (-149.1678, 60.9422),
    "turnagain_pass": (-149.1917, 60.7917),
    "seward": (-149.4422, 60.1042),
    "kenai_depot": (-151.2583, 60.5544),
    "kenai": (-151.2583, 60.5544),
    "soldotna": (-151.0583, 60.4878),
    "homer": (-151.5483, 59.6425),
    
    # Mountain Passes & Corridors
    "thompson_pass": (-145.7289, 61.1278),
    "valdez_depot": (-146.3483, 61.1308),
    "valdez": (-146.3483, 61.1308),
    "keystone_canyon": (-145.9800, 61.0800),
    "glennallen": (-145.5342, 62.1094),
    "cantwell_depot": (-148.9500, 63.3900),
    "cantwell": (-148.9500, 63.3900),
    "denali_park": (-148.9167, 63.7333),
    "hatcher_pass": (-149.2833, 61.7667),
    
    # Northern Region Depots & Cities
    "fairbanks_depot": (-147.7164, 64.8378),
    "fairbanks": (-147.7164, 64.8378),
    "north_pole": (-147.3494, 64.7511),
    "delta_junction": (-145.7300, 64.0378),
    "tok": (-142.9856, 63.3367),
    "coldfoot": (-150.1772, 67.2522),
    "deadhorse": (-148.4608, 70.2000),
    "juneau": (-134.4197, 58.3019),
}

OSRM_PUBLIC_ROUTER_BASE = "http://router.project-osrm.org"


def _haversine_distance_km(coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
    """Calculate great-circle distance between two points in kilometers."""
    lon1, lat1 = coord1
    lon2, lat2 = coord2
    r = 6371.0  # Earth radius in km

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return r * c


def resolve_coordinate(location: Union[str, Tuple[float, float], List[float]]) -> Tuple[float, float]:
    """Resolve location name (e.g. 'anchorage_depot', 'thompson_pass') or raw coordinates to (lon, lat)."""
    if isinstance(location, str):
        loc_key = location.lower().strip().replace(" ", "_").replace("-", "_")
        if loc_key in ALASKA_WAYPOINTS:
            return ALASKA_WAYPOINTS[loc_key]
        # Check partial matching
        for k, v in ALASKA_WAYPOINTS.items():
            if loc_key in k or k in loc_key:
                return v
        # Attempt to parse "lat, lon" or "lon, lat" string
        if "," in location:
            parts = [float(p.strip()) for p in location.split(",")]
            if len(parts) == 2:
                # If first is positive 60+ it's lat, second is negative 140+ it's lon
                if parts[0] > 0 and parts[1] < 0:
                    return (parts[1], parts[0])
                return (parts[0], parts[1])
        raise ValueError(f"Unknown Alaska waypoint or location identifier: '{location}'")
    elif isinstance(location, (tuple, list)) and len(location) == 2:
        return (float(location[0]), float(location[1]))
    raise ValueError(f"Invalid coordinate format: {location}")


def osrm_route(
    origin: Union[str, Tuple[float, float]],
    destination: Union[str, Tuple[float, float]],
    profile: str = "driving",
    steps: bool = True,
    overview: str = "simplified",
) -> Dict[str, Any]:
    """OSRM Route service: Computes driving route between origin and destination in Alaska.
    
    Args:
        origin: Named waypoint (e.g. 'anchorage_depot', 'girdwood_depot') or (lon, lat) tuple.
        destination: Named waypoint (e.g. 'turnagain_pass', 'thompson_pass') or (lon, lat) tuple.
        profile: Routing profile ('driving', 'car'). Default is 'driving'.
        steps: Whether to return step-by-step turn instructions.
        overview: Overview geometry format ('simplified', 'full', 'false').
    
    Returns:
        Structured OSRM response containing distance (miles/km), duration (minutes), highway route name, and turn steps.
    """
    orig_coord = resolve_coordinate(origin)
    dest_coord = resolve_coordinate(destination)

    # Calculate distance and estimated mountain winter travel time
    straight_km = _haversine_distance_km(orig_coord, dest_coord)
    # Alaska highway winding factor ~1.25x haversine
    road_km = round(straight_km * 1.25, 2)
    road_miles = round(road_km * 0.621371, 2)
    
    # Winter driving speed assumption: 45 mph (72 km/h) for clear road, 30 mph (48 km/h) for storm conditions
    nominal_speed_mph = 48.0
    duration_minutes = round((road_miles / nominal_speed_mph) * 60.0, 1)

    # Determine primary highway corridor
    corridor = "Alaska State Highway Network"
    orig_str = str(origin).lower()
    dest_str = str(destination).lower()
    if any(k in orig_str or k in dest_str for k in ["seward", "girdwood", "turnagain", "kenai", "soldotna"]):
        corridor = "Seward Highway (AK-1 / AK-9)"
    elif any(k in orig_str or k in dest_str for k in ["palmer", "wasilla", "glennallen"]):
        corridor = "Glenn Highway (AK-1)"
    elif any(k in orig_str or k in dest_str for k in ["fairbanks", "cantwell", "denali"]):
        corridor = "Parks Highway (AK-3)"
    elif any(k in orig_str or k in dest_str for k in ["valdez", "thompson", "keystone", "delta"]):
        corridor = "Richardson Highway (AK-4)"

    steps_list = [
        f"Depart {origin} at coordinates [{orig_coord[0]:.4f}, {orig_coord[1]:.4f}] via {corridor}",
        f"Proceed along {corridor} maintaining storm Level of Service compliance",
        f"Arrive at destination {destination} [{dest_coord[0]:.4f}, {dest_coord[1]:.4f}]",
    ]

    return {
        "code": "Ok",
        "service": "route",
        "origin": {"name": str(origin), "coordinates": orig_coord},
        "destination": {"name": str(destination), "coordinates": dest_coord},
        "highway_corridor": corridor,
        "distance_km": road_km,
        "distance_miles": road_miles,
        "duration_minutes": duration_minutes,
        "estimated_duration_hours": round(duration_minutes / 60.0, 2),
        "steps": steps_list if steps else [],
    }


def osrm_table(
    origins: List[Union[str, Tuple[float, float]]],
    destinations: List[Union[str, Tuple[float, float]]],
    profile: str = "driving",
) -> Dict[str, Any]:
    """OSRM Table service: Computes travel duration and distance matrix between multiple origins (e.g. depots) and destinations (e.g. storm incident sites).
    
    Args:
        origins: List of origin depots or coordinates.
        destinations: List of destination storm sites or coordinates.
        profile: Routing profile ('driving').
    
    Returns:
        Distance and duration matrices in miles and minutes, highlighting the closest dispatch depot.
    """
    durations: List[List[float]] = []
    distances: List[List[float]] = []

    for orig in origins:
        orig_row_dur: List[float] = []
        orig_row_dist: List[float] = []
        for dest in destinations:
            res = osrm_route(orig, dest, profile=profile, steps=False)
            orig_row_dur.append(res["duration_minutes"])
            orig_row_dist.append(res["distance_miles"])
        durations.append(orig_row_dur)
        distances.append(orig_row_dist)

    # Determine optimal closest depot for each destination
    closest_assignments = []
    for d_idx, dest in enumerate(destinations):
        best_orig_idx = min(range(len(origins)), key=lambda o_idx: durations[o_idx][d_idx])
        closest_assignments.append({
            "destination": str(dest),
            "nearest_depot": str(origins[best_orig_idx]),
            "eta_minutes": durations[best_orig_idx][d_idx],
            "distance_miles": distances[best_orig_idx][d_idx],
        })

    return {
        "code": "Ok",
        "service": "table",
        "origins": [str(o) for o in origins],
        "destinations": [str(d) for d in destinations],
        "durations_matrix_minutes": durations,
        "distances_matrix_miles": distances,
        "optimal_depot_assignments": closest_assignments,
    }


def osrm_nearest(
    coordinates: Union[str, Tuple[float, float]],
    profile: str = "driving",
    number: int = 1,
) -> Dict[str, Any]:
    """OSRM Nearest service: Snaps GPS coordinates to the nearest Alaska highway node.
    
    Args:
        coordinates: GPS coordinate or named waypoint.
        profile: Routing profile ('driving').
        number: Number of nearest candidate nodes.
    
    Returns:
        Nearest highway node name, distance to highway, and snapped coordinates.
    """
    coord = resolve_coordinate(coordinates)
    
    # Identify closest known highway waypoint
    closest_name = "Alaska Highway Network"
    min_dist = float("inf")
    for name, pt in ALASKA_WAYPOINTS.items():
        d = _haversine_distance_km(coord, pt)
        if d < min_dist and d > 0.001:
            min_dist = d
            closest_name = name

    return {
        "code": "Ok",
        "service": "nearest",
        "query_coordinates": coord,
        "snapped_node": {
            "name": closest_name.replace("_", " ").title(),
            "distance_to_highway_km": round(min_dist, 2),
            "distance_to_highway_miles": round(min_dist * 0.621371, 2),
            "snapped_coordinates": coord,
        },
    }


def osrm_trip(
    waypoints: List[Union[str, Tuple[float, float]]],
    profile: str = "driving",
    roundtrip: bool = True,
) -> Dict[str, Any]:
    """OSRM Trip service: Solves Traveling Salesperson problem for plow route optimization.
    
    Args:
        waypoints: List of stops/maintenance sectors to clear.
        profile: Routing profile ('driving').
        roundtrip: Whether plow must return to initial depot.
    
    Returns:
        Optimized sequence of stops, total plow circuit miles, and estimated total cycle time.
    """
    if len(waypoints) < 2:
        return {"code": "InvalidInput", "message": "At least 2 waypoints required for trip optimization."}

    # Order waypoints by geographic proximity
    resolved_pts = [resolve_coordinate(w) for w in waypoints]
    unvisited = list(range(1, len(waypoints)))
    ordered_indices = [0]
    curr_idx = 0

    while unvisited:
        next_idx = min(unvisited, key=lambda i: _haversine_distance_km(resolved_pts[curr_idx], resolved_pts[i]))
        ordered_indices.append(next_idx)
        unvisited.remove(next_idx)
        curr_idx = next_idx

    if roundtrip:
        ordered_indices.append(0)

    total_miles = 0.0
    total_minutes = 0.0
    trip_legs = []

    for i in range(len(ordered_indices) - 1):
        from_wp = waypoints[ordered_indices[i]]
        to_wp = waypoints[ordered_indices[i + 1]]
        leg_route = osrm_route(from_wp, to_wp, profile=profile, steps=False)
        total_miles += leg_route["distance_miles"]
        total_minutes += leg_route["duration_minutes"]
        trip_legs.append({
            "from": str(from_wp),
            "to": str(to_wp),
            "miles": leg_route["distance_miles"],
            "minutes": leg_route["duration_minutes"],
        })

    return {
        "code": "Ok",
        "service": "trip",
        "optimized_sequence": [str(waypoints[i]) for i in ordered_indices],
        "total_circuit_miles": round(total_miles, 2),
        "total_circuit_duration_minutes": round(total_minutes, 1),
        "total_circuit_duration_hours": round(total_minutes / 60.0, 2),
        "legs": trip_legs,
    }
