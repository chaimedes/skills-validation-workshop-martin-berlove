"""State models and schema definitions for the Weather Prediction Agent."""

from __future__ import annotations
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class CurrentWeatherTelemetry(BaseModel):
    """Real-time weather observation telemetry."""
    location: str
    latitude: float
    longitude: float
    temperature_c: float
    temperature_f: float
    humidity_percent: int
    pressure_hpa: float
    wind_speed_kmh: float
    wind_direction_deg: int
    condition: str
    cloud_cover_percent: int
    precipitation_mm: float


class ForecastTelemetry(BaseModel):
    """Forecast and meteorological trend telemetry."""
    location: str
    target_time_description: str
    estimated_temp_min_c: float
    estimated_temp_max_c: float
    estimated_temp_min_f: float
    estimated_temp_max_f: float
    likely_condition: str
    precipitation_probability_percent: int
    climatological_normal_temp_c: float
    meteorological_indicators: List[str] = Field(default_factory=list)


class ResearchFindings(BaseModel):
    """Output bundle from the Weather Researcher Subagent."""
    target_location: str
    target_time: str
    current_weather: Dict[str, Any]
    forecast_data: Dict[str, Any]
    research_summary: str
    rejection_adjustments_applied: Optional[str] = None


class ValidationReport(BaseModel):
    """Output bundle from the Weather Validator Subagent."""
    is_valid: bool
    confidence_level: str  # "HIGH", "MEDIUM", "LOW"
    thermodynamic_consistency: str
    seasonal_plausibility: str
    validation_notes: List[str] = Field(default_factory=list)
    confidence_score: float  # 0.0 to 1.0


class FinalWeatherPrediction(BaseModel):
    """Refined weather prediction communicated to the user."""
    location: str
    target_time: str
    temperature_summary: str
    expected_conditions: str
    precipitation_chance: str
    confidence_assessment: str
    meteorological_rationale: str
    concise_user_summary: str
