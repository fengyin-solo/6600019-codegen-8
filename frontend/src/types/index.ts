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
  phaseType: string
  arrivalTime: number
  confidence: number
  method: string
  description: string
}

export interface StationSummary {
  station: Station
  distanceDeg?: number
  azimuth?: number
  arrivals: ArrivalSummary[]
}

export interface EventSummary {
  event: SeismicEvent
  magnitudeClass: string
  depthClass: string
  estimatedLocalMagnitude?: number
}

export interface ReportConclusion {
  title: string
  content: string
  priority: 'high' | 'medium' | 'low'
}

export interface WaveformQuality {
  snr: number
  signalDuration: number
  qualityLevel: 'excellent' | 'good' | 'fair' | 'poor'
}

export interface AnalysisReport {
  reportId: string
  generatedAt: string
  eventSummary: EventSummary
  stationSummary: StationSummary
  picks: PhasePick[]
  sPInterval?: number
  estimatedDistanceKm?: number
  waveformQuality: WaveformQuality
  conclusions: ReportConclusion[]
  processingParams: {
    staWindow: number
    ltaWindow: number
    threshold: number
  }
}
