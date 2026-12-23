"""
Pydantic Schemas for Parkinson's Disease Screening Request and Response.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class TouchPoint(BaseModel):
    """Single touchscreen MotionEvent coordinate & timestamp sample."""
    x: float = Field(..., description="X coordinate in screen pixels")
    y: float = Field(..., description="Y coordinate in screen pixels")
    timestamp_ms: float = Field(..., description="Relative sample timestamp in milliseconds")


class TouchDrawingTask(BaseModel):
    """Touchscreen trajectory data for a drawing task (spiral or meander)."""
    task_type: str = Field(..., description="Task type: 'archimedean_spiral' or 'meander_line'")
    points: List[TouchPoint] = Field(..., min_length=10, description="Chronological touch points")


class VoiceAudioPayload(BaseModel):
    """Raw audio payload or pre-extracted voice parameters."""
    sample_rate_hz: int = Field(44100, description="Audio sampling rate in Hz (default 44100)")
    duration_seconds: float = Field(..., description="Audio recording duration in seconds")
    audio_base64: Optional[str] = Field(None, description="Base64-encoded 16-bit PCM audio stream")


class MultimodalScreeningRequest(BaseModel):
    """Multimodal request payload containing both voice and touch signals."""
    device_id: Optional[str] = Field(None, description="Anonymous device/session ID")
    voice_payload: VoiceAudioPayload = Field(..., description="Sustained phonation audio payload")
    drawing_tasks: List[TouchDrawingTask] = Field(..., min_length=1, description="Guided drawing tasks")


class ModalRiskAssessment(BaseModel):
    """Single modal screening probability assessment."""
    modality: str = Field(..., description="'voice' or 'handwriting'")
    raw_probability: float = Field(..., ge=0.0, le=1.0, description="Uncalibrated model prediction")
    calibrated_probability: float = Field(..., ge=0.0, le=1.0, description="Calibrated risk probability")
    variance: float = Field(..., ge=0.0, description="Model variance across forest trees")


class UncertaintyInterval(BaseModel):
    """Monte Carlo 95% uncertainty interval."""
    confidence_level: float = Field(0.95, description="Confidence interval coverage (e.g. 0.95)")
    lower_bound: float = Field(..., ge=0.0, le=1.0, description="Lower risk bound")
    upper_bound: float = Field(..., ge=0.0, le=1.0, description="Upper risk bound")
    epistemic_std: float = Field(..., ge=0.0, description="Monte Carlo sample standard deviation")


class ScreeningResponse(BaseModel):
    """Calibrated multimodal screening result."""
    screening_id: str = Field(..., description="Unique screening request tracking ID")
    timestamp_utc: str = Field(..., description="UTC ISO timestamp of screening evaluation")
    fused_screening_risk_score: float = Field(..., ge=0.0, le=1.0, description="Fused screening risk probability")
    risk_category: str = Field(..., description="Risk category: 'Low Screening Risk', 'Moderate Screening Risk', or 'Elevated Screening Risk'")
    uncertainty_interval: UncertaintyInterval = Field(..., description="Monte Carlo 95% confidence interval")
    voice_assessment: Optional[ModalRiskAssessment] = Field(None, description="Voice modal assessment")
    handwriting_assessment: Optional[ModalRiskAssessment] = Field(None, description="Handwriting modal assessment")
    medical_disclaimer: str = Field(
        default=(
            "DISCLAIMER: This output represents an estimated statistical screening risk score derived from digital biomarkers. "
            "It is intended solely for research and preliminary screening purposes and DOES NOT CONSTITUTE A MEDICAL DIAGNOSIS. "
            "If you have health concerns or notice neurological symptoms, please consult a licensed medical physician or neurologist for clinical evaluation."
        ),
        description="Mandatory clinical disclaimer statement"
    )
