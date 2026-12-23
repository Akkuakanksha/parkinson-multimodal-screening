package com.parkinsons.screening.data.model

import com.google.gson.annotations.SerializedName

/**
 * Single touchscreen touch coordinate & timestamp sample captured via MotionEvent.
 */
data class TouchPointPayload(
    @SerializedName("x") val x: Float,
    @SerializedName("y") val y: Float,
    @SerializedName("timestamp_ms") val timestampMs: Double
)

/**
 * Guided drawing task trajectory dataset (Archimedean spiral or meander line).
 */
data class TouchDrawingTaskPayload(
    @SerializedName("task_type") val taskType: String,
    @SerializedName("points") val points: List<TouchPointPayload>
)

/**
 * Audio recording metadata and base64 PCM stream payload.
 */
data class VoiceAudioPayload(
    @SerializedName("sample_rate_hz") val sampleRateHz: Int = 44100,
    @SerializedName("duration_seconds") val durationSeconds: Double,
    @SerializedName("audio_base64") val audioBase64: String? = null
)

/**
 * Combined multimodal screening request payload sent to backend API.
 */
data class MultimodalScreeningRequestPayload(
    @SerializedName("device_id") val deviceId: String? = null,
    @SerializedName("voice_payload") val voicePayload: VoiceAudioPayload,
    @SerializedName("drawing_tasks") val drawingTasks: List<TouchDrawingTaskPayload>
)

/**
 * Monte Carlo 95% uncertainty interval returned by server.
 */
data class UncertaintyIntervalResponse(
    @SerializedName("confidence_level") val confidenceLevel: Double,
    @SerializedName("lower_bound") val lowerBound: Double,
    @SerializedName("upper_bound") val upperBound: Double,
    @SerializedName("epistemic_std") val epistemicStd: Double
)

/**
 * Calibrated screening assessment response payload.
 */
data class ScreeningResponsePayload(
    @SerializedName("screening_id") val screeningId: String,
    @SerializedName("timestamp_utc") val timestampUtc: String,
    @SerializedName("fused_screening_risk_score") val fusedScreeningRiskScore: Double,
    @SerializedName("risk_category") val riskCategory: String,
    @SerializedName("uncertainty_interval") val uncertaintyInterval: UncertaintyIntervalResponse,
    @SerializedName("medical_disclaimer") val medicalDisclaimer: String
)
