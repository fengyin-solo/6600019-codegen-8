from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from app.services.seismic_service import process_waveform, generate_analysis_report

router = APIRouter()


class GenerateReportRequest(BaseModel):
    waveform: Dict[str, Any]
    picks: List[Dict[str, Any]]
    event: Dict[str, Any]
    station: Dict[str, Any]
    processing_params: Dict[str, Any]


@router.post("/waveform/upload")
async def upload_waveform(file: UploadFile = File(...)):
    """Upload SAC/miniSEED file and run analysis."""
    content = await file.read()
    result = process_waveform(content, file.filename or "unknown")
    return result


@router.post("/waveform/report")
async def generate_report(request: GenerateReportRequest):
    """Generate comprehensive analysis report after phase picking."""
    try:
        report = generate_analysis_report(
            waveform=request.waveform,
            picks=request.picks,
            event=request.event,
            station=request.station,
            processing_params=request.processing_params
        )
        return {"success": True, "report": report}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")


@router.get("/waveform/stations")
def get_stations():
    """Get station list."""
    return [
        {"id": "STA01", "name": "BJI", "latitude": 39.9, "longitude": 116.4, "elevation": 45},
        {"id": "STA02", "name": "SSE", "latitude": 31.2, "longitude": 121.5, "elevation": 10},
    ]


@router.get("/waveform/events")
def get_events():
    """Get seismic event catalog."""
    return [
        {"id": "1", "magnitude": 4.2, "depth": 12.5, "originTime": "2025-01-15T08:23:41Z", "location": "四川雅安"},
        {"id": "2", "magnitude": 3.8, "depth": 8.3, "originTime": "2025-01-14T14:12:05Z", "location": "云南大理"},
    ]
