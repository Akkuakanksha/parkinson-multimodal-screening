package com.parkinsons.screening

import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import com.parkinsons.screening.data.api.ApiService
import com.parkinsons.screening.ui.screens.*

enum class AppScreen { WELCOME, CONSENT, ENROLLMENT, VOICE, HANDWRITING, WAITING, RESULT }

class MainActivity : ComponentActivity() {

    private lateinit var apiService: ApiService

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        apiService = ApiService.create("http://10.208.115.181:8000/")

        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    ScreeningAppNavigation(apiService = apiService)
                }
            }
        }
    }
}

@Composable
fun ScreeningAppNavigation(apiService: ApiService) {
    var currentScreen by remember { mutableStateOf(AppScreen.WELCOME) }
    var participantId by remember { mutableStateOf("") }
    var sessionId by remember { mutableStateOf("") }
    var probVoice by remember { mutableStateOf(0.5) }
    var probHandwriting by remember { mutableStateOf(0.5) }

    when (currentScreen) {
        AppScreen.WELCOME -> {
            WelcomeScreen(
                onStartClicked = { currentScreen = AppScreen.CONSENT }
            )
        }
        AppScreen.CONSENT -> {
            ConsentScreen(
                onConsentAgreed = { currentScreen = AppScreen.ENROLLMENT },
                onConsentDeclined = { currentScreen = AppScreen.WELCOME }
            )
        }
        AppScreen.ENROLLMENT -> {
            EnrollmentScreen(
                apiService = apiService,
                onEnrollmentSuccess = { pid, sid ->
                    participantId = pid
                    sessionId = sid
                    currentScreen = AppScreen.VOICE
                },
                onError = { _ -> }
            )
        }
        AppScreen.VOICE -> {
            VoiceScreen(
                apiService = apiService,
                participantId = participantId,
                sessionId = sessionId,
                onVoiceSuccess = { pv ->
                    probVoice = pv
                    currentScreen = AppScreen.HANDWRITING
                }
            )
        }
        AppScreen.HANDWRITING -> {
            HandwritingScreen(
                apiService = apiService,
                participantId = participantId,
                sessionId = sessionId,
                onHandwritingSuccess = { ph ->
                    probHandwriting = ph
                    currentScreen = AppScreen.WAITING
                }
            )
        }
        AppScreen.WAITING -> {
            WaitingScreen(
                apiService = apiService,
                sessionId = sessionId,
                onClinicianLocked = {
                    currentScreen = AppScreen.RESULT
                }
            )
        }
        AppScreen.RESULT -> {
            ResultScreen(
                apiService = apiService,
                probVoice = probVoice,
                probHandwriting = probHandwriting,
                onFinished = {
                    currentScreen = AppScreen.WELCOME
                }
            )
        }
    }
}
