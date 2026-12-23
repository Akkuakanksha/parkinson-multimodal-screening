package com.parkinsons.screening.data.api

import com.parkinsons.screening.data.model.*
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Response
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.*
import java.util.concurrent.TimeUnit

interface ApiService {

    @POST("/api/supervised/enroll")
    suspend fun enrollParticipant(
        @Body request: EnrollRequest
    ): Response<EnrollResponse>

    @POST("/api/voice/screen")
    suspend fun screenVoice(
        @Body request: VoiceFeatureRequest
    ): Response<VoiceScreenResponse>

    @POST("/api/handwriting/screen")
    suspend fun screenHandwriting(
        @Body request: HandwritingRequest
    ): Response<HandwritingScreenResponse>

    @POST("/api/fusion/screen")
    suspend fun fuseMultimodal(
        @Body request: MultimodalFusionRequest
    ): Response<MultimodalFusionResponse>

    @GET("/api/supervised/clinical_assessment/{session_id}")
    suspend fun checkClinicalAssessmentLock(
        @Path("session_id") sessionId: String
    ): Response<ClinicalAssessmentResponse>

    @POST("/api/supervised/deviation")
    suspend fun logDeviation(
        @Body request: ProtocolDeviationRequest
    ): Response<Map<String, Any>>

    companion object {
        private const val DEFAULT_BASE_URL = "http://10.208.115.181:8000/"

        fun create(baseUrl: String = DEFAULT_BASE_URL): ApiService {
            val loggingInterceptor = HttpLoggingInterceptor().apply {
                level = HttpLoggingInterceptor.Level.BODY
            }

            val client = OkHttpClient.Builder()
                .connectTimeout(15, TimeUnit.SECONDS)
                .readTimeout(15, TimeUnit.SECONDS)
                .writeTimeout(15, TimeUnit.SECONDS)
                .addInterceptor(loggingInterceptor)
                .build()

            return Retrofit.Builder()
                .baseUrl(baseUrl)
                .client(client)
                .addConverterFactory(GsonConverterFactory.create())
                .build()
                .create(ApiService::class.java)
        }
    }
}
