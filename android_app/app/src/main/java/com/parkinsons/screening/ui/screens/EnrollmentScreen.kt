package com.parkinsons.screening.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.parkinsons.screening.data.api.ApiService
import com.parkinsons.screening.data.model.EnrollRequest
import kotlinx.coroutines.launch

@Composable
fun EnrollmentScreen(
    apiService: ApiService,
    onEnrollmentSuccess: (participantId: String, sessionId: String) -> Unit,
    onError: (String) -> Unit
) {
    var isLoading by remember { mutableStateOf(false) }
    var errorMessage by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = MaterialTheme.colorScheme.background
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            Text(
                text = "Participant Enrollment",
                fontSize = 22.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )
            Spacer(modifier = Modifier.height(16.dp))

            Text(
                text = "Connecting to study server to issue pseudonymous identifiers (PILOT-XXXXXX-hash)...",
                fontSize = 14.sp,
                color = MaterialTheme.colorScheme.onBackground
            )

            Spacer(modifier = Modifier.height(32.dp))

            if (isLoading) {
                CircularProgressIndicator()
                Spacer(modifier = Modifier.height(16.dp))
                Text(text = "Creating session...", fontSize = 14.sp)
            } else {
                Button(
                    onClick = {
                        isLoading = true
                        errorMessage = null
                        scope.launch {
                            try {
                                val response = apiService.enrollParticipant(EnrollRequest())
                                isLoading = false
                                if (response.isSuccessful && response.body() != null) {
                                    val body = response.body()!!
                                    onEnrollmentSuccess(body.studyParticipantId, body.sessionId)
                                } else {
                                    errorMessage = "Enrollment failed: HTTP ${response.code()}"
                                    onError(errorMessage!!)
                                }
                            } catch (e: Exception) {
                                isLoading = false
                                errorMessage = "Network Error: ${e.localizedMessage}"
                                onError(errorMessage!!)
                            }
                        }
                    },
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(56.dp)
                ) {
                    Text(text = "Confirm & Issue Session ID", fontSize = 16.sp, fontWeight = FontWeight.Bold)
                }
            }

            errorMessage?.let { msg ->
                Spacer(modifier = Modifier.height(16.dp))
                Text(text = msg, color = MaterialTheme.colorScheme.error, fontSize = 14.sp)
            }
        }
    }
}
