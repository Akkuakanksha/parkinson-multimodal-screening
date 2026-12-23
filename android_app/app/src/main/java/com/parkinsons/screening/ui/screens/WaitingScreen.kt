package com.parkinsons.screening.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.parkinsons.screening.data.api.ApiService
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
fun WaitingScreen(
    apiService: ApiService,
    sessionId: String,
    onClinicianLocked: () -> Unit
) {
    var checkCount by remember { mutableStateOf(0) }
    var isPolling by remember { mutableStateOf(true) }
    var statusText by remember { mutableStateOf("Checking clinician assessment lock state...") }
    val scope = rememberCoroutineScope()

    LaunchedEffect(key1 = sessionId) {
        while (isPolling) {
            try {
                val resp = apiService.checkClinicalAssessmentLock(sessionId)
                if (resp.isSuccessful && resp.body()?.assessment != null) {
                    val record = resp.body()!!.assessment!!
                    if (record.assessmentLocked == 1) {
                        isPolling = false
                        onClinicianLocked()
                        break
                    }
                }
            } catch (e: Exception) {
                // Ignore transient network errors during polling
            }
            checkCount++
            statusText = "Waiting for independent clinician assessment... (Checked $checkCount times)"
            delay(3000)
        }
    }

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
            CircularProgressIndicator(modifier = Modifier.size(64.dp))
            Spacer(modifier = Modifier.height(24.dp))

            Text(
                text = "Recordings Completed",
                fontSize = 22.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )
            Spacer(modifier = Modifier.height(12.dp))

            Text(
                text = "Please hand the device to or wait for the study clinician.\n\n" +
                        "DOUBLE-BLIND PROTECTION:\n" +
                        "ML screening outputs remain server-locked until the clinician submits and locks their independent clinical ground-truth assessment.",
                fontSize = 14.sp,
                textAlign = TextAlign.Center,
                lineHeight = 20.sp,
                color = MaterialTheme.colorScheme.onBackground
            )

            Spacer(modifier = Modifier.height(24.dp))
            Text(text = statusText, fontSize = 12.sp, color = MaterialTheme.colorScheme.secondary)

            Spacer(modifier = Modifier.height(32.dp))
            Button(
                onClick = {
                    scope.launch {
                        try {
                            val resp = apiService.checkClinicalAssessmentLock(sessionId)
                            if (resp.isSuccessful && resp.body()?.assessment?.assessmentLocked == 1) {
                                isPolling = false
                                onClinicianLocked()
                            }
                        } catch (_: Exception) {}
                    }
                }
            ) {
                Text("Check Lock Status Manually")
            }
        }
    }
}
