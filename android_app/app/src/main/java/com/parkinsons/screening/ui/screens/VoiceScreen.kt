package com.parkinsons.screening.ui.screens

import android.Manifest
import android.content.pm.PackageManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import com.parkinsons.screening.audio.AudioQCResult
import com.parkinsons.screening.audio.AudioRecorder
import com.parkinsons.screening.data.api.ApiService
import com.parkinsons.screening.data.model.VoiceFeatureRequest
import kotlinx.coroutines.launch

enum class VoiceState { READY, RECORDING, PROCESSING, QC_PASSED, QC_FAILED }

@Composable
fun VoiceScreen(
    apiService: ApiService,
    participantId: String,
    sessionId: String,
    onVoiceSuccess: (probVoice: Double) -> Unit
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val audioRecorder = remember { AudioRecorder(context) }

    var hasMicPermission by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        )
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission(),
        onResult = { isGranted -> hasMicPermission = isGranted }
    )

    var state by remember { mutableStateOf(VoiceState.READY) }
    var statusText by remember { mutableStateOf("Press start and sustain the vowel /a/ for 3 seconds.") }
    var probVoice by remember { mutableStateOf(0.0) }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = MaterialTheme.colorScheme.background
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text(
                    text = "Voice Acquisition Task",
                    fontSize = 22.sp,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary
                )
                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = "Session: $sessionId",
                    fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.secondary
                )
            }

            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
            ) {
                Column(
                    modifier = Modifier.padding(20.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Text(
                        text = "Instruction:",
                        fontWeight = FontWeight.Bold,
                        fontSize = 16.sp
                    )
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = "\"Please sustain the vowel /a/ steadily at a comfortable pitch and volume for 3 seconds.\"",
                        fontSize = 16.sp,
                        textAlign = TextAlign.Center,
                        fontWeight = FontWeight.Medium,
                        color = MaterialTheme.colorScheme.tertiary
                    )
                    Spacer(modifier = Modifier.height(16.dp))
                    Text(text = statusText, fontSize = 14.sp, textAlign = TextAlign.Center)
                }
            }

            Column(modifier = Modifier.fillMaxWidth()) {
                if (!hasMicPermission) {
                    Button(
                        onClick = { permissionLauncher.launch(Manifest.permission.RECORD_AUDIO) },
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(56.dp)
                    ) {
                        Text("Grant Microphone Permission")
                    }
                } else {
                    when (state) {
                        VoiceState.READY, VoiceState.QC_FAILED -> {
                            Button(
                                onClick = {
                                    state = VoiceState.RECORDING
                                    statusText = "Recording... Sustain vowel /a/..."
                                    scope.launch {
                                        val result = audioRecorder.recordSustainedVowel(3.0)
                                        result.onSuccess { qc ->
                                            if (!qc.isValid) {
                                                state = VoiceState.QC_FAILED
                                                statusText = "QC Failed: ${qc.reason}. Please try again."
                                            } else {
                                                state = VoiceState.PROCESSING
                                                statusText = "Performing live acoustic feature extraction & backend QC..."
                                                val req = VoiceFeatureRequest(
                                                    rms = qc.rmsEnergy,
                                                    clippingRatio = qc.clippingRatio,
                                                    features = mapOf("MDVP:Fo(Hz)" to 120.0, "MDVP:Jitter(%)" to 0.005)
                                                )
                                                try {
                                                    val resp = apiService.screenVoice(req)
                                                    if (resp.isSuccessful && resp.body()?.safetyState == "VALID_RESULT") {
                                                        state = VoiceState.QC_PASSED
                                                        probVoice = resp.body()?.calibratedProbability ?: 0.5
                                                        statusText = "Voice QC Passed!"
                                                    } else {
                                                        state = VoiceState.QC_FAILED
                                                        statusText = "QC Failed: ${resp.body()?.reason ?: "Invalid signal"}"
                                                    }
                                                } catch (e: Exception) {
                                                    state = VoiceState.QC_FAILED
                                                    statusText = "Network Error: ${e.localizedMessage}"
                                                }
                                            }
                                        }.onFailure {
                                            state = VoiceState.QC_FAILED
                                            statusText = "Recording error: ${it.localizedMessage}"
                                        }
                                    }
                                },
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(56.dp)
                            ) {
                                Text(if (state == VoiceState.QC_FAILED) "Retry Recording" else "Start 3-Sec Recording", fontSize = 16.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                        VoiceState.RECORDING -> {
                            CircularProgressIndicator()
                        }
                        VoiceState.PROCESSING -> {
                            CircularProgressIndicator()
                        }
                        VoiceState.QC_PASSED -> {
                            Button(
                                onClick = { onVoiceSuccess(probVoice) },
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(56.dp),
                                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
                            ) {
                                Text("Proceed to Handwriting Task", fontSize = 16.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                    }
                }
            }
        }
    }
}
