"""MCP Server & Public API Client for Alaska Road Weather (RWIS), Alaska 511 Road Status, and Fleet Tracking.

Supplements agent with live environmental, pavement surface, and traffic telemetry across Alaska corridors.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


# Mock live RWIS sensor data reflecting dynamic Alaska corridor conditions
ALASKA_RWIS_SENSORS: Dict[str, Dict[str, Any]] = {
    "turnagain_pass": {
        "sensor_id": "RWIS-AK1-MP68.5",
        "location_name": "Seward Highway MP 68.5 (Turnagain Pass Summit)",
        "elevation_ft": 988,
        "pavement_surface_temp_f": 18.5,
        "subsurface_temp_f": 22.0,
        "air_temp_f": 14.0,
        "surface_condition": "Compact Snow & Ice",
        "grip_friction_coefficient": 0.28,  # Slippery (<0.35)
        "freeze_point_temp_f": 28.0,
        "chemical_factor_percent": 12.0,
        "wind_speed_mph": 34.0,
        "wind_gust_mph": 48.0,
        "wind_direction": "SE",
        "visibility_miles": 0.25,
        "precipitation_type": "Heavy Snow",
        "snow_accumulation_rate_in_hr": 1.5,
    },
    "thompson_pass": {
        "sensor_id": "RWIS-AK4-MP26.0",
        "location_name": "Richardson Highway MP 26.0 (Thompson Pass Summit)",
        "elevation_ft": 2805,
        "pavement_surface_temp_f": 8.0,
        "subsurface_temp_f": 12.0,
        "air_temp_f": 4.0,
        "surface_condition": "Deep Snowpack & Drifting",
        "grip_friction_coefficient": 0.18,  # Critical ice/snow
        "freeze_point_temp_f": 26.0,
        "chemical_factor_percent": 5.0,
        "wind_speed_mph": 42.0,
        "wind_gust_mph": 62.0,
        "wind_direction": "NNE",
        "visibility_miles": 0.1,
        "precipitation_type": "Severe Blizzard Snow",
        "snow_accumulation_rate_in_hr": 2.5,
    },
    "anchorage_bowl": {
        "sensor_id": "RWIS-AK1-MP118.0",
        "location_name": "Glenn/Seward Interchange (Anchorage Bowl)",
        "elevation_ft": 120,
        "pavement_surface_temp_f": 28.5,
        "subsurface_temp_f": 30.0,
        "air_temp_f": 31.0,
        "surface_condition": "Wet Ice / Freezing Rain",
        "grip_friction_coefficient": 0.24,
        "freeze_point_temp_f": 31.5,
        "chemical_factor_percent": 25.0,
        "wind_speed_mph": 12.0,
        "wind_gust_mph": 18.0,
        "wind_direction": "S",
        "visibility_miles": 1.5,
        "precipitation_type": "Freezing Rain / Sleet",
        "snow_accumulation_rate_in_hr": 0.4,
    },
    "palmer_glenn_hwy": {
        "sensor_id": "RWIS-AK1-MP34.0",
        "location_name": "Glenn Highway MP 34.0 (Matanuska River Flats)",
        "elevation_ft": 240,
        "pavement_surface_temp_f": 15.0,
        "subsurface_temp_f": 18.0,
        "air_temp_f": 11.0,
        "surface_condition": "Glaze Ice & High Wind Drift",
        "grip_friction_coefficient": 0.31,
        "freeze_point_temp_f": 27.0,
        "chemical_factor_percent": 18.0,
        "wind_speed_mph": 38.0,
        "wind_gust_mph": 55.0,
        "wind_direction": "E",
        "visibility_miles": 0.5,
        "precipitation_type": "Blowing Snow",
        "snow_accumulation_rate_in_hr": 0.8,
    },
    "fairbanks_parks_hwy": {
        "sensor_id": "RWIS-AK3-MP358.0",
        "location_name": "Parks Highway MP 358.0 (Fairbanks South Approach)",
        "elevation_ft": 450,
        "pavement_surface_temp_f": -18.0,
        "subsurface_temp_f": -14.0,
        "air_temp_f": -22.0,
        "surface_condition": "Dry Hard-Packed Snow",
        "grip_friction_coefficient": 0.42,
        "freeze_point_temp_f": 20.0,
        "chemical_factor_percent": 0.0,
        "wind_speed_mph": 8.0,
        "wind_gust_mph": 12.0,
        "wind_direction": "N",
        "visibility_miles": 4.0,
        "precipitation_type": "Ice Fog / Light Flurries",
        "snow_accumulation_rate_in_hr": 0.1,
    },
}

ALASKA_511_FEED: Dict[str, Dict[str, Any]] = {
    "seward_highway": {
        "corridor": "Seward Highway (AK-1 / AK-9)",
        "milepost_range": "MP 0.0 to MP 127.0",
        "overall_status": "Difficult Driving Conditions",
        "active_restrictions": [
            "Level 2 Mandatory Chains for Commercial Vehicles MP 37 to MP 68 (Turnagain Pass)",
            "Active plow crews operating between MP 75 (Girdwood) and MP 115 (Potter Marsh)",
        ],
        "closures": [],
        "avalanche_hazard": "HIGH - Turnagain Pass corridor under advisory",
        "last_updated": "2026-12-04T12:45:00 AKST",
    },
    "richardson_highway": {
        "corridor": "Richardson Highway (AK-4)",
        "milepost_range": "MP 12.0 to MP 85.0 (Keystone Canyon to Tonsina)",
        "overall_status": "ROAD CLOSED - Avalanche Mitigation & Severe Blizzard",
        "active_restrictions": [
            "Full Roadway Closure MP 12.0 to MP 42.0 (Thompson Pass Summit)",
            "Emergency gate closures active at MP 12 Keystone Canyon and MP 42 Tsina River",
        ],
        "closures": [
            {
                "from_mp": 12.0,
                "to_mp": 42.0,
                "reason": "Extreme avalanche hazard and zero-visibility blizzard",
                "detour_available": False,
                "expected_reopening": "Pending artillery hazard mitigation and storm abatement",
            }
        ],
        "avalanche_hazard": "EXTREME - AK DOT&PF Avalanche Team active",
        "last_updated": "2026-12-04T12:30:00 AKST",
    },
    "glenn_highway": {
        "corridor": "Glenn Highway (AK-1)",
        "milepost_range": "MP 0.0 to MP 66.0 (Anchorage to Palmer)",
        "overall_status": "Difficult Driving - High Crosswinds",
        "active_restrictions": [
            "High Wind Advisory: Gusts up to 55 mph Matanuska Flats (MP 28 to MP 36)",
            "Commercial high-profile vehicles advised to exercise extreme caution",
        ],
        "closures": [],
        "avalanche_hazard": "LOW",
        "last_updated": "2026-12-04T12:15:00 AKST",
    },
    "parks_highway": {
        "corridor": "Parks Highway (AK-3)",
        "milepost_range": "MP 0.0 to MP 362.0 (Wasilla to Fairbanks)",
        "overall_status": "Fair to Difficult - Extreme Cold in Interior",
        "active_restrictions": [
            "Extreme Cold Advisory: -22°F north of Cantwell (MP 210 to MP 362)",
            "Abrasive sand traction applied; no chemical brine melting active",
        ],
        "closures": [],
        "avalanche_hazard": "MODERATE near Windy Bridge",
        "last_updated": "2026-12-04T12:00:00 AKST",
    },
}

ALASKA_DEPOT_FLEET_STATUS: Dict[str, Dict[str, Any]] = {
    "anchorage_depot": {
        "depot_name": "Anchorage Central Maintenance Station",
        "active_shift": "Bravo Shift (12-Hour Storm Cycle)",
        "available_tandem_plows": 14,
        "available_motor_graders": 4,
        "available_rotary_blowers": 2,
        "liquid_brine_trucks": 6,
        "salt_brine_gallons_storage": 45000,
        "sand_aggregate_tons_storage": 12000,
        "assigned_corridors": ["Glenn Hwy MP 0-18", "Seward Hwy MP 115-127", "Anchorage Expressways"],
    },
    "girdwood_depot": {
        "depot_name": "Girdwood Maintenance Station",
        "active_shift": "Alpha Shift (12-Hour Storm Cycle)",
        "available_tandem_plows": 6,
        "available_motor_graders": 2,
        "available_rotary_blowers": 3,
        "liquid_brine_trucks": 2,
        "salt_brine_gallons_storage": 15000,
        "sand_aggregate_tons_storage": 8000,
        "assigned_corridors": ["Seward Hwy MP 75-115", "Turnagain Pass North Approach"],
    },
    "valdez_depot": {
        "depot_name": "Thompson Pass / Valdez Maintenance Station",
        "active_shift": "Emergency 24-Hour Continuous Alpha/Bravo",
        "available_tandem_plows": 8,
        "available_motor_graders": 3,
        "available_rotary_blowers": 5,  # High rotary capacity for heavy snow
        "liquid_brine_trucks": 0,  # Below chemical melting thresholds
        "salt_brine_gallons_storage": 5000,
        "sand_aggregate_tons_storage": 25000,
        "assigned_corridors": ["Richardson Hwy MP 12-85", "Thompson Pass", "Keystone Canyon"],
    },
    "palmer_depot": {
        "depot_name": "Palmer / Mat-Su Maintenance Station",
        "active_shift": "Bravo Shift (12-Hour Storm Cycle)",
        "available_tandem_plows": 10,
        "available_motor_graders": 3,
        "available_rotary_blowers": 1,
        "liquid_brine_trucks": 4,
        "salt_brine_gallons_storage": 30000,
        "sand_aggregate_tons_storage": 14000,
        "assigned_corridors": ["Glenn Hwy MP 18-66", "Palmer-Wasilla Hwy", "Knik-Goose Bay Rd"],
    },
    "fairbanks_depot": {
        "depot_name": "Fairbanks Peger Road Maintenance Station",
        "active_shift": "Bravo Shift (12-Hour Extreme Cold Cycle)",
        "available_tandem_plows": 12,
        "available_motor_graders": 6,
        "available_rotary_blowers": 2,
        "liquid_brine_trucks": 0,
        "salt_brine_gallons_storage": 8000,
        "sand_aggregate_tons_storage": 35000,
        "assigned_corridors": ["Parks Hwy MP 305-362", "Steese Hwy", "Richardson Hwy MP 340-362"],
    },
}


def get_rwis_road_conditions(location_key: str) -> Dict[str, Any]:
    """Retrieve live RWIS pavement temperature, friction, wind, and precipitation readings.
    
    Args:
        location_key: Identifier such as 'turnagain_pass', 'thompson_pass', 'anchorage_bowl', 'palmer_glenn_hwy', 'fairbanks_parks_hwy'.
    
    Returns:
        Structured sensor telemetry including pavement surface temp, grip friction, and snowfall rate.
    """
    key = location_key.lower().strip().replace(" ", "_").replace("-", "_")
    if key in ALASKA_RWIS_SENSORS:
        return {"status": "success", "data": ALASKA_RWIS_SENSORS[key]}
    
    # Fuzzy match
    for k, v in ALASKA_RWIS_SENSORS.items():
        if key in k or k in key:
            return {"status": "success", "data": v}

    return {
        "status": "error",
        "message": f"Sensor location '{location_key}' not found. Available: {list(ALASKA_RWIS_SENSORS.keys())}",
    }


def get_alaska_511_road_status(corridor_key: str) -> Dict[str, Any]:
    """Retrieve official Alaska 511 highway traffic status, chain law mandates, closures, and advisories.
    
    Args:
        corridor_key: Identifier such as 'seward_highway', 'richardson_highway', 'glenn_highway', 'parks_highway'.
    
    Returns:
        Structured 511 incident report including closures, chain laws, and driving conditions.
    """
    key = corridor_key.lower().strip().replace(" ", "_").replace("-", "_")
    if key in ALASKA_511_FEED:
        return {"status": "success", "data": ALASKA_511_FEED[key]}
    
    for k, v in ALASKA_511_FEED.items():
        if key in k or k in key:
            return {"status": "success", "data": v}

    return {
        "status": "error",
        "message": f"Corridor '{corridor_key}' not found in 511 feed. Available: {list(ALASKA_511_FEED.keys())}",
    }


def get_maintenance_fleet_status(depot_key: str) -> Dict[str, Any]:
    """Retrieve available equipment (tandem plows, graders, rotary blowers, brine trucks) and material inventory for a maintenance depot.
    
    Args:
        depot_key: Maintenance depot identifier ('anchorage_depot', 'girdwood_depot', 'valdez_depot', 'palmer_depot', 'fairbanks_depot').
    
    Returns:
        Depot resource counts, material reserves, active shift, and assigned highway coverage segments.
    """
    key = depot_key.lower().strip().replace(" ", "_").replace("-", "_")
    if key in ALASKA_DEPOT_FLEET_STATUS:
        return {"status": "success", "data": ALASKA_DEPOT_FLEET_STATUS[key]}
    
    for k, v in ALASKA_DEPOT_FLEET_STATUS.items():
        if key in k or k in key:
            return {"status": "success", "data": v}

    return {
        "status": "error",
        "message": f"Depot '{depot_key}' not found. Available: {list(ALASKA_DEPOT_FLEET_STATUS.keys())}",
    }
