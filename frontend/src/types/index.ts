export interface WaveformData {
  time: number[]
  bhz: number[]
  bhn: number[]
  bhe: number[]
  samplingRate: number
}

export interface PhasePick {
  id: string
  type: 'P' | 'S'
  time: number
  confidence: number
  method: string
}

export interface Station {
  id: string
  name: string
  latitude: number
  longitude: number
  elevation: number
}

export interface SeismicEvent {
  id: string
  magnitude: number
  depth: number
  originTime: string
  location: string
}

export interface ArrivalSummary {
  phase_type: string
  arrival_time: number
  confidence: number
  method: string
  description: string
}

export interface StationSummary {
  station: Station
  distance_deg?: number
  azimuth?: number
  arrivals: ArrivalSummary[]
}

export interface EventSummary {
  event: SeismicEvent
  magnitude_class: string
  depth_class: string
  estimated_local_magnitude?: number
}

export interface ReportConclusion {
  title: string
  content: string
  priority: 'high' | 'medium' | 'low'
}

export interface WaveformQuality {
  snr: number
  signal_duration: number
  quality_level: 'excellent' | 'good' | 'fair' | 'poor'
}

export interface AnalysisReport {
  report_id: string
  generated_at: string
  event_summary: EventSummary
  station_summary: StationSummary
  picks: PhasePick[]
  s_p_interval?: number
  estimated_distance_km?: number
  waveform_quality: WaveformQuality
  conclusions: ReportConclusion[]
  processing_params: {
    staWindow: number
    ltaWindow: number
    threshold: number
  }
}
