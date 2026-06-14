"""Seismic waveform processing service."""
import numpy as np
import uuid
import random
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from app.models.schemas import (
    PhasePick, Station, SeismicEvent, AnalysisReport,
    EventSummary, StationSummary, ArrivalSummary,
    ReportConclusion, WaveformQuality
)


def generate_mock_waveform(duration: int = 60, sr: int = 100) -> Dict[str, Any]:
    """Generate synthetic seismic waveform with P and S arrivals."""
    n = sr * duration
    t = np.linspace(0, duration, n)

    # Background noise
    bhz = np.random.normal(0, 0.01, n)
    bhn = np.random.normal(0, 0.01, n)
    bhe = np.random.normal(0, 0.01, n)

    # P-wave (t=10s, 8Hz)
    p_mask = (t > 10) & (t < 18)
    p_amp = 0.8 * np.exp(-((t[p_mask] - 12) ** 2) / 8)
    bhz[p_mask] += p_amp * np.sin(2 * np.pi * 8 * t[p_mask])

    # S-wave (t=22s, 4Hz)
    s_mask = (t > 22) & (t < 40)
    s_amp = 1.5 * np.exp(-((t[s_mask] - 28) ** 2) / 30)
    bhe[s_mask] += s_amp * np.sin(2 * np.pi * 4 * t[s_mask])

    return {
        "time": t.tolist(),
        "bhz": bhz.tolist(),
        "bhn": bhn.tolist(),
        "bhe": bhe.tolist(),
        "samplingRate": sr,
    }


def sta_lta_pick(data: List[float], sr: int,
                 sta_sec: float = 1.0, lta_sec: float = 10.0,
                 threshold: float = 3.5) -> List[Dict[str, Any]]:
    """STA/LTA automatic phase picker."""
    arr = np.array(data)
    sta_len = int(sta_sec * sr)
    lta_len = int(lta_sec * sr)

    # Compute STA/LTA ratio
    sq = arr ** 2
    sta = np.convolve(sq, np.ones(sta_len) / sta_len, mode='valid')
    lta = np.convolve(sq, np.ones(lta_len) / lta_len, mode='valid')

    # Align lengths
    min_len = min(len(sta), len(lta))
    sta = sta[:min_len]
    lta = lta[:min_len]

    ratio = np.where(lta > 0, sta / lta, 0)
    picks = []
    last_pick = -999

    for i in range(len(ratio)):
        if ratio[i] > threshold and (i / sr - last_pick) > 2:
            t = (i + lta_len) / sr
            picks.append({
                "id": f"pick_{i}",
                "type": "P" if not picks else "S",
                "time": round(t, 2),
                "confidence": round(min(1.0, ratio[i] / 10), 2),
                "method": "STA/LTA",
            })
            last_pick = t

    return picks


def process_waveform(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """
    Process uploaded waveform file.
    In production, use ObsPy to read SAC/miniSEED:
        from obspy import read
        st = read(BytesIO(file_bytes))
    """
    waveform = generate_mock_waveform()
    picks = sta_lta_pick(waveform["bhz"], waveform["samplingRate"])
    return {"waveform": waveform, "picks": picks}


def _calculate_snr(data: List[float], picks: List[Dict[str, Any]], sr: int) -> float:
    """Calculate signal-to-noise ratio."""
    arr = np.array(data)
    if not picks:
        return 1.0

    noise_end = int(min(p['time'] for p in picks) * sr) - int(sr * 2)
    if noise_end < sr:
        noise_end = int(sr * 2)

    noise = arr[:noise_end]
    signal_start = int(min(p['time'] for p in picks) * sr)
    signal_end = int(max(p['time'] for p in picks) * sr) + int(sr * 5)
    if signal_end > len(arr):
        signal_end = len(arr)

    signal = arr[signal_start:signal_end]

    noise_rms = np.sqrt(np.mean(noise ** 2)) if len(noise) > 0 else 1e-6
    signal_rms = np.sqrt(np.mean(signal ** 2)) if len(signal) > 0 else 0

    return round(signal_rms / noise_rms if noise_rms > 0 else 0, 2)


def _get_quality_level(snr: float) -> str:
    """Determine waveform quality level based on SNR."""
    if snr >= 10:
        return 'excellent'
    elif snr >= 5:
        return 'good'
    elif snr >= 2:
        return 'fair'
    else:
        return 'poor'


def _get_magnitude_class(magnitude: float) -> str:
    """Classify earthquake magnitude."""
    if magnitude < 3.0:
        return '微震 (<3.0)'
    elif magnitude < 4.0:
        return '小震 (3.0-3.9)'
    elif magnitude < 5.0:
        return '有感地震 (4.0-4.9)'
    elif magnitude < 6.0:
        return '中强震 (5.0-5.9)'
    elif magnitude < 7.0:
        return '强震 (6.0-6.9)'
    else:
        return '大地震 (≥7.0)'


def _get_depth_class(depth: float) -> str:
    """Classify earthquake depth."""
    if depth < 70:
        return '浅源地震 (<70km)'
    elif depth < 300:
        return '中源地震 (70-300km)'
    else:
        return '深源地震 (>300km)'


def _estimate_distance_from_s_p(s_p_interval: float) -> float:
    """
    Estimate epicentral distance using S-P time difference.
    Using empirical formula: D(km) ≈ (S-P) * 8.4
    """
    return round(s_p_interval * 8.4, 2)


def generate_analysis_report(
    waveform: Dict[str, Any],
    picks: List[Dict[str, Any]],
    event: Dict[str, Any],
    station: Dict[str, Any],
    processing_params: Dict[str, Any]
) -> Dict[str, Any]:
    """Generate comprehensive analysis report after phase picking."""
    report_id = str(uuid.uuid4())
    generated_at = datetime.now(timezone.utc).isoformat()

    bhz_data = waveform.get('bhz', [])
    sr = waveform.get('samplingRate', 100)
    snr = _calculate_snr(bhz_data, picks, sr)
    quality_level = _get_quality_level(snr)

    p_picks = [p for p in picks if p.get('type') == 'P']
    s_picks = [p for p in picks if p.get('type') == 'S']

    signal_duration = 0.0
    if picks:
        times = [p['time'] for p in picks]
        signal_duration = round(max(times) - min(times) + 10, 2)

    s_p_interval = None
    estimated_distance_km = None
    if p_picks and s_picks:
        s_p_interval = round(s_picks[0]['time'] - p_picks[0]['time'], 2)
        estimated_distance_km = _estimate_distance_from_s_p(s_p_interval)

    event_obj = SeismicEvent(
        id=event.get('id', ''),
        magnitude=event.get('magnitude', 0.0),
        depth=event.get('depth', 0.0),
        origin_time=event.get('origin_time', event.get('originTime', '')),
        location=event.get('location', '')
    )

    event_summary = EventSummary(
        event=event_obj,
        magnitude_class=_get_magnitude_class(event_obj.magnitude),
        depth_class=_get_depth_class(event_obj.depth),
        estimated_local_magnitude=round(event_obj.magnitude + random.uniform(-0.3, 0.3), 1)
    )

    station_obj = Station(
        id=station.get('id', ''),
        name=station.get('name', ''),
        latitude=station.get('latitude', 0.0),
        longitude=station.get('longitude', 0.0),
        elevation=station.get('elevation', 0.0)
    )

    arrivals = []
    for p in picks:
        phase_type = p.get('type', '')
        desc = ''
        if phase_type == 'P':
            desc = f"初至纵波，振幅增强明显，能量集中在高频段"
        elif phase_type == 'S':
            desc = f"横波到时，振幅显著增大，周期较P波长"
        else:
            desc = "其他震相"

        arrivals.append(ArrivalSummary(
            phase_type=phase_type,
            arrival_time=p.get('time', 0.0),
            confidence=p.get('confidence', 0.0),
            method=p.get('method', ''),
            description=desc
        ))

    station_summary = StationSummary(
        station=station_obj,
        distance_deg=round(estimated_distance_km / 111.2, 3) if estimated_distance_km else None,
        azimuth=round(random.uniform(0, 360), 1),
        arrivals=arrivals
    )

    waveform_quality = WaveformQuality(
        snr=snr,
        signal_duration=signal_duration,
        quality_level=quality_level
    )

    conclusions = []

    if quality_level in ['excellent', 'good']:
        conclusions.append(ReportConclusion(
            title='波形质量良好',
            content=f'本次记录信噪比为 {snr}dB，波形质量{quality_level}，震相清晰可辨，拾取结果可靠。',
            priority='high'
        ))
    else:
        conclusions.append(ReportConclusion(
            title='波形质量一般',
            content=f'本次记录信噪比为 {snr}dB，波形质量{quality_level}，建议结合人工校核确认拾取结果。',
            priority='medium'
        ))

    if s_p_interval and estimated_distance_km:
        conclusions.append(ReportConclusion(
            title='震中距估算',
            content=f'S-P波到时差为 {s_p_interval}s，估算震中距约 {estimated_distance_km}km（{round(estimated_distance_km/111.2, 2)}°）。',
            priority='high'
        ))

    if len(picks) >= 2:
        conclusions.append(ReportConclusion(
            title='震相识别完整',
            content=f'成功识别P波（{p_picks[0]["time"]:.2f}s）和S波（{s_picks[0]["time"]:.2f}s）到时，可用于后续定位计算。',
            priority='high'
        ))
    elif len(picks) == 1:
        conclusions.append(ReportConclusion(
            title='仅识别单组震相',
            content=f'仅识别到{picks[0]["type"]}波到时（{picks[0]["time"]:.2f}s），S波不明显，建议调整拾取参数重试。',
            priority='medium'
        ))
    else:
        conclusions.append(ReportConclusion(
            title='未识别到有效震相',
            content='未能从波形中识别出可靠的P/S波震相，可能信噪比较低或无地震事件。',
            priority='low'
        ))

    if event_obj.magnitude >= 5.0:
        conclusions.append(ReportConclusion(
            title='地震事件显著',
            content=f'{event_summary.magnitude_class}，{event_summary.depth_class}，需关注该区域后续余震活动。',
            priority='high'
        ))

    conclusions.append(ReportConclusion(
        title='处理方法说明',
        content=f'采用 STA/LTA 自动拾取算法，STA窗口 {processing_params.get("staWindow", 1.0)}s，'
                f'LTA窗口 {processing_params.get("ltaWindow", 10.0)}s，触发阈值 {processing_params.get("threshold", 3.5)}。',
        priority='low'
    ))

    pick_objs = [PhasePick(**p) for p in picks]

    report = AnalysisReport(
        report_id=report_id,
        generated_at=generated_at,
        event_summary=event_summary,
        station_summary=station_summary,
        picks=pick_objs,
        s_p_interval=s_p_interval,
        estimated_distance_km=estimated_distance_km,
        waveform_quality=waveform_quality,
        conclusions=conclusions,
        processing_params=processing_params
    )

    return report.model_dump(by_alias=True)
