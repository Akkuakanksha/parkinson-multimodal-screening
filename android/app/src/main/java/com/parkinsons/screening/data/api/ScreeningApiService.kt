package com.parkinsons.screening.data.api

import com.parkinsons.screening.data.model.MultimodalScreeningRequestPayload
import com.parkinsons.screening.data.model.ScreeningResponsePayload
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST

/**
 * Retrofit REST API Client interface for Parkinson's Disease Screening Service.
 */
interface ScreeningApiService {

    @GET("api/v1/health")
    suspend fun checkHealth(): Response<Map<String, Any>>

    @POST("api/v1/screen")
    suspend fun submitScreening(
        @Body request: MultimodalScreeningRequestPayload
    ): Response<ScreeningResponsePayload>
}
