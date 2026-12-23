package com.parkinsons.screening.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun ConsentScreen(
    onConsentAgreed: () -> Unit,
    onConsentDeclined: () -> Unit
) {
    Surface(
        modifier = Modifier.fillMaxSize(),
        color = MaterialTheme.colorScheme.background
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = "Informed Research Consent",
                fontSize = 22.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )
            Spacer(modifier = Modifier.height(16.dp))

            Card(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(16.dp)
                        .verticalScroll(rememberScrollState())
                ) {
                    Text(
                        text = "APPROVED PROTOCOL CONSENT TEXT (v2.0-frozen)",
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.tertiary
                    )
                    Spacer(modifier = Modifier.height(12.dp))
                    Text(
                        text = "By participating in this research study, you agree to provide acoustic voice recordings and touchscreen handwriting trajectories for scientific analysis.\n\n" +
                                "NON-DIAGNOSTIC DISCLAIMER:\n" +
                                "This application provides research screening information only and does not diagnose Parkinson's disease or replace a medical professional.\n\n" +
                                "PRIVACY & PROTECTION:\n" +
                                "1. Your data are stored under a pseudonymous identifier (PILOT-XXXXXX-hash).\n" +
                                "2. No direct personal identifiers (name, phone, email, Aadhaar, hospital ID) are attached to your biometrics.\n" +
                                "3. Raw audio files are permanently zeroed/deleted after feature extraction.\n" +
                                "4. You may withdraw consent at any time without penalty.\n\n" +
                                "Do you voluntarily agree to participate in this study?",
                        fontSize = 14.sp,
                        lineHeight = 22.sp
                    )
                }
            }

            Spacer(modifier = Modifier.height(16.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                OutlinedButton(
                    onClick = onConsentDeclined,
                    modifier = Modifier
                        .weight(1f)
                        .height(50.dp)
                ) {
                    Text(text = "I Do Not Agree")
                }
                Spacer(modifier = Modifier.width(16.dp))
                Button(
                    onClick = onConsentAgreed,
                    modifier = Modifier
                        .weight(1f)
                        .height(50.dp)
                ) {
                    Text(text = "I Agree", fontWeight = FontWeight.Bold)
                }
            }
        }
    }
}
