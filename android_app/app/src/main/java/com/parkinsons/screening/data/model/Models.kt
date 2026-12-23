package com.parkinsons.screening.data.model

import com.google.gson.annotations.SerializedName

data class EnrollRequest(
    @SerializedName("study_mode") val studyMode: String = "SUPERVISED_PILOT"
)

data class EnrollResponse(
    @SerializedName("status") val status: String,
    @SerializedName("study_participant_id") val studyParticipantId: String,
    @SerializedName("session_id") val sessionId: String,
    @SerializedName("consent_id") val consentId: String,
    @SerializedName("study_mode") val studyMode: String,
    @SerializedName("session_stage") val sessionStage: String
)

data class VoiceFeatureRequest(
    @SerializedName("features") val features: Map<String, Double>? = null,
    @SerializedName("rms") val rms: Double = 0.05,
    @SerializedName("clipping_ratio") val clippingRatio: Double = 0.0,
    @SerializedName("device_model") val deviceModel: String = "Android Smartphone",
    @SerializedName("os_version") val osVersion: String = "Android 14",
    @SerializedName("sampling_rate") val samplingRate: Int = 44100,
    @SerializedName("recording_duration") val recordingDuration: Double = 3.0,
    @SerializedName("feature_extraction_version") val featureExtractionVersion: String = "oxford_22_v2.0",
    @SerializedName("model_version") val modelVersion: String = "exp_v1_rf_v2.0"
)

data class VoiceScreenResponse(
    @SerializedName("status") val status: String,
    @SerializedName("safety_state") val safetyState: String,
    @SerializedName("reason") val reason: String?,
    @SerializedName("raw_probability") val rawProbability: Double?,
    @SerializedName("calibrated_probability") val calibratedProbability: Double?,
    @SerializedName("model_version") val modelVersion: String,
    @SerializedName("calibration_version") val calibrationVersion: String
)

data class TouchPoint(
    @SerializedName("x") val x: Float,
    @SerializedName("y") val y: Float,
    @SerializedName("t") val t: Float
)

data class HandwritingRequest(
    @SerializedName("trajectory") val trajectory: List<TouchPoint>,
    @SerializedName("task_id") val taskId: String = "Spiral_Task_1",
    @SerializedName("device_model") val deviceModel: String = "Android Smartphone",
    @SerializedName("os_version") val osVersion: String = "Android 14"
)

data class HandwritingScreenResponse(
    @SerializedName("status") val status: String,
    @SerializedName("safety_state") val safetyState: String,
    @SerializedName("reason") val reason: String?,
    @SerializedName("raw_probability") val rawProbability: Double?,
    @SerializedName("calibrated_probability") val calibratedProbability: Double?,
    @SerializedName("model_version") val modelVersion: String,
    @SerializedName("calibration_version") val calibrationVersion: String
)

data class MultimodalFusionRequest(
    @SerializedName("prob_voice") val probVoice: Double,
    @SerializedName("prob_handwriting") val probHandwriting: Double,
    @SerializedName("voice_safety_state") val voiceSafetyState: String = "VALID_RESULT",
    @SerializedName("handwriting_safety_state") val handwritingSafetyState: String = "VALID_RESULT"
)

data class MultimodalFusionResponse(
    @SerializedName("status") val status: String,
    @SerializedName("fused_probability") val fusedProbability: Double?,
    @SerializedName("screening_indication") val screeningIndication: String,
    @SerializedName("safety_state") val safetyState: String,
    @SerializedName("fusion_version") val fusionVersion: String
)

data class ClinicalAssessmentResponse(
    @SerializedName("status") val status: String,
    @SerializedName("assessment") val assessment: BlindedAssessmentRecord?
)

data class BlindedAssessmentRecord(
    @SerializedName("assessment_id") val assessmentId: String,
    @SerializedName("session_id") val sessionId: String,
    @SerializedName("study_participant_id") val studyParticipantId: String,
    @SerializedName("diagnostic_category") val diagnosticCategory: String?,
    @SerializedName("blinded_to_ml_prediction") val blindedToMlPrediction: Int,
    @SerializedName("assessment_locked") val assessmentLocked: Int
)

data class ProtocolDeviationRequest(
    @SerializedName("study_participant_id") val studyParticipantId: String,
    @SerializedName("deviation_type") val deviationType: String,
    @SerializedName("description") val description: String,
    @SerializedName("severity") val severity: String = "MINOR",
    @SerializedName("corrective_action") val correctiveAction: String = "",
    @SerializedName("session_id") val sessionId: String? = null,
    @SerializedName("operator_id") val operatorId: String = "OPERATOR-ANDROID"
)
