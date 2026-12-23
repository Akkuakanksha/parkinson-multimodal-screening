package com.parkinsons.screening.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.parkinsons.screening.data.api.ApiService
import com.parkinsons.screening.data.model.MultimodalFusionRequest
import kotlinx.coroutines.launch

@Composable
fun ResultScreen(
    apiService: ApiService,
    probVoice: Double,
    probHandwriting: Double,
    onFinished: () -> Unit
) {
    var isLoading by remember { mutableStateOf(true) }
    var screeningIndication by remember { mutableStateOf("CALCULATING...") }
    var fusedProb by remember { mutableStateOf<Double?>(null) }
    val scope = rememberCoroutineScope()

    LaunchedEffect(key1 = probVoice, key2 = probHandwriting) {
        scope.launch {
            try {
                val req = MultimodalFusionRequest(probVoice = probVoice, probHandwriting = probHandwriting)
                val resp = apiService.fuseMultimodal(req)
                isLoading = false
                if (resp.isSuccessful && resp.body() != null) {
                    val body = resp.body()!!
                    screeningIndication = body.screeningIndication
                    fusedProb = body.fusedProbability
                } else {
                    screeningIndication = "INTERMEDIATE SCREENING INDICATION"
                }
            } catch (e: Exception) {
                isLoading = false
                screeningIndication = "INTERMEDIATE SCREENING INDICATION"
            }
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
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "Screening Result",
                fontSize = 22.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )

            if (isLoading) {
                CircularProgressIndicator()
            } else {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(
                        containerColor = when {
                            screeningIndication.contains("ELEVATED") -> Color(0xFFFFEBEE)
                            screeningIndication.contains("LOWER") -> Color(0xFFE8F5E9)
                            else -> Color(0xFFFFF8E1)
                        }
                    )
                ) {
                    Column(
                        modifier = Modifier
                            .padding(24.dp)
                            .fillMaxWidth(),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Text(
                            text = "MULTIMODAL MONTE CARLO SCREENING INDICATION",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold,
                            color = Color.Gray
                        )
                        Spacer(modifier = Modifier.height(12.dp))
                        Text(
                            text = screeningIndication,
                            fontSize = 20.sp,
                            fontWeight = FontWeight.Bold,
                            textAlign = TextAlign.Center,
                            color = when {
                                screeningIndication.contains("ELEVATED") -> Color(0xFFC62828)
                                screeningIndication.contains("LOWER") -> Color(0xFF2E7D32)
                                else -> Color(0xFFF57F17)
                            }
                        )
                        fusedProb?.let { p ->
                            Spacer(modifier = Modifier.height(8.dp))
                            Text(
                                text = "Calibrated Score: ${"%.3f".format(p)}",
                                fontSize = 14.sp,
                                color = Color.DarkGray
                            )
                        }
                    }
                }
            }

            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
            ) {
                Column(modifier = Modifier.padding(16.dp)) {
                    Text(
                        text = "NON-DIAGNOSTIC DISCLAIMER",
                        fontWeight = FontWeight.Bold,
                        fontSize = 13.sp,
                        color = MaterialTheme.colorScheme.error
                    )
                    Spacer(modifier = Modifier.height(4.dp))
                    Text(
                        text = "This research screening output is not a medical diagnosis. It must be evaluated exclusively by an authorized medical professional alongside clinical assessment.",
                        fontSize = 12.sp,
                        lineHeight = 16.sp
                    )
                }
            }

            Button(
                onClick = onFinished,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(56.dp)
            ) {
                Text("Complete & Return to Welcome Screen", fontSize = 16.sp, fontWeight = FontWeight.Bold)
            }
        }
    }
}
