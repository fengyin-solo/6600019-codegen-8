from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
from typing import List, Optional


class CamelCaseBase(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class PhasePick(CamelCaseBase):
    id: str
    type: str
    time: float
    confidence: float
    method: str


class Station(CamelCaseBase):
    id: str
    name: str
    latitude: float
    longitude: float
    elevation: float


class SeismicEvent(CamelCaseBase):
    id: str
    magnitude: float
    depth: float
    origin_time: str
    location: str


class ArrivalSummary(CamelCaseBase):
    phase_type: str
    arrival_time: float
    confidence: float
    method: str
    description: str


class StationSummary(CamelCaseBase):
    station: Station
    distance_deg: Optional[float] = None
    azimuth: Optional[float] = None
    arrivals: List[ArrivalSummary]


class EventSummary(CamelCaseBase):
    event: SeismicEvent
    magnitude_class: str
    depth_class: str
    estimated_local_magnitude: Optional[float] = None


class ReportConclusion(CamelCaseBase):
    title: str
    content: str
    priority: str


class WaveformQuality(CamelCaseBase):
    snr: float
    signal_duration: float
    quality_level: str


class AnalysisReport(CamelCaseBase):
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
