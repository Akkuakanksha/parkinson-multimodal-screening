package com.parkinsons.screening.ui.screens

import android.view.MotionEvent
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.ExperimentalComposeUiApi
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInteropFilter
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.parkinsons.screening.data.api.ApiService
import com.parkinsons.screening.data.model.HandwritingRequest
import com.parkinsons.screening.data.model.TouchPoint
import kotlinx.coroutines.launch

@OptIn(ExperimentalComposeUiApi::class)
@Composable
fun HandwritingScreen(
    apiService: ApiService,
    participantId: String,
    sessionId: String,
    onHandwritingSuccess: (probHandwriting: Double) -> Unit
) {
    val scope = rememberCoroutineScope()
    val points = remember { mutableStateListOf<TouchPoint>() }
    var path by remember { mutableStateOf(Path()) }

    var statusText by remember { mutableStateOf("Trace the spiral smoothly from center outward using your index finger.") }
    var isSubmitting by remember { mutableStateOf(false) }
    var isQcPassed by remember { mutableStateOf(false) }
    var probHandwriting by remember { mutableStateOf(0.0) }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = MaterialTheme.colorScheme.background
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = "Dynamic Handwriting Task",
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )
            Text(
                text = "Session: $sessionId",
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.secondary
            )
            Spacer(modifier = Modifier.height(8.dp))

            Text(
                text = statusText,
                fontSize = 13.sp,
                textAlign = TextAlign.Center,
                modifier = Modifier.padding(horizontal = 8.dp)
            )

            Spacer(modifier = Modifier.height(8.dp))

            // Touchscreen Drawing Canvas capturing x,y,t ONLY
            Box(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth()
                    .border(2.dp, MaterialTheme.colorScheme.outline, RoundedCornerShape(12.dp))
                    .background(Color.White, RoundedCornerShape(12.dp))
                    .pointerInteropFilter { event ->
                        when (event.action) {
                            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_MOVE -> {
                                val x = event.x
                                val y = event.y
                                val t = System.currentTimeMillis().toFloat()
                                points.add(TouchPoint(x, y, t))

                                val newPath = Path().apply {
                                    addPath(path)
                                    if (points.size == 1) {
                                        moveTo(x, y)
                                    } else {
                                        lineTo(x, y)
                                    }
                                }
                                path = newPath
                                true
                            }
                            else -> false
                        }
                    }
            ) {
                Canvas(modifier = Modifier.fillMaxSize()) {
                    drawPath(
                        path = path,
                        color = Color(0xFF1E88E5),
                        style = Stroke(width = 6f)
                    )
                }

                if (points.isEmpty()) {
                    Text(
                        text = "Draw Spiral Here",
                        color = Color.LightGray,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.align(Alignment.Center)
                    )
                }
            }

            Spacer(modifier = Modifier.height(12.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                OutlinedButton(
                    onClick = {
                        points.clear()
                        path = Path()
                        isQcPassed = false
                        statusText = "Canvas cleared. Trace the spiral smoothly."
                    },
                    modifier = Modifier.weight(1f)
                ) {
                    Text("Clear Canvas")
                }
                Spacer(modifier = Modifier.width(12.dp))

                if (isQcPassed) {
                    Button(
                        onClick = { onHandwritingSuccess(probHandwriting) },
                        modifier = Modifier.weight(1f)
                    ) {
                        Text("Proceed", fontWeight = FontWeight.Bold)
                    }
                } else {
                    Button(
                        onClick = {
                            if (points.size < 15) {
                                statusText = "QC Failure: Insufficient touch points recorded (${points.size} < 15). Trace a fuller spiral."
                                return@Button
                            }
                            isSubmitting = true
                            statusText = "Performing live trajectory kinematic QC & backend validation..."
                            scope.launch {
                                try {
                                    val req = HandwritingRequest(trajectory = points.toList())
                                    val resp = apiService.screenHandwriting(req)
                                    isSubmitting = false
                                    if (resp.isSuccessful && resp.body()?.safetyState == "VALID_RESULT") {
                                        isQcPassed = true
                                        probHandwriting = resp.body()?.calibratedProbability ?: 0.5
                                        statusText = "Handwriting QC Passed! (${points.size} points captured)"
                                    } else {
                                        statusText = "QC Failure: ${resp.body()?.reason ?: "Invalid trajectory"}"
                                    }
                                } catch (e: Exception) {
                                    isSubmitting = false
                                    statusText = "Network Error: ${e.localizedMessage}"
                                }
                            }
                        },
                        modifier = Modifier.weight(1f),
                        enabled = !isSubmitting && points.isNotEmpty()
                    ) {
                        Text(if (isSubmitting) "Validating..." else "Submit Spiral")
                    }
                }
            }
        }
    }
}
