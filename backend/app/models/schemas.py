from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class PhasePick(BaseModel):
    id: str
    type: str  # 'P' or 'S'
    time: float
    confidence: float
    method: str


class Station(BaseModel):
    id: str
    name: str
    latitude: float
    longitude: float
    elevation: float


class SeismicEvent(BaseModel):
    id: str
    magnitude: float
    depth: float
    origin_time: str
    location: str


class ArrivalSummary(BaseModel):
    phase_type: str
    arrival_time: float
    confidence: float
    method: str
    description: str


class StationSummary(BaseModel):
    station: Station
    distance_deg: Optional[float] = None
    azimuth: Optional[float] = None
    arrivals: List[ArrivalSummary]


class EventSummary(BaseModel):
    event: SeismicEvent
    magnitude_class: str
    depth_class: str
    estimated_local_magnitude: Optional[float] = None


class ReportConclusion(BaseModel):
    title: str
    content: str
    priority: str  # 'high', 'medium', 'low'


class WaveformQuality(BaseModel):
    snr: float
    signal_duration: float
    quality_level: str  # 'excellent', 'good', 'fair', 'poor'


class AnalysisReport(BaseModel):
    report_id: str
    generated_at: str
    event_summary: EventSummary
    station_summary: StationSummary
    picks: List[PhasePick]
    s_p_interval: Optional[float] = None
    estimated_distance_km: Optional[float] = None
    waveform_quality: WaveformQuality
    conclusions: List[ReportConclusion]
    processing_params: dict
