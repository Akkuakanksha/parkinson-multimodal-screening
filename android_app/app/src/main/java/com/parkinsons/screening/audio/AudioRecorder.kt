package com.parkinsons.screening.audio

import android.annotation.SuppressLint
import android.content.Context
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileOutputStream
import kotlin.math.sqrt

data class AudioQCResult(
    val isValid: Boolean,
    val rmsEnergy: Double,
    val clippingRatio: Double,
    val sampleCount: Int,
    val safetyState: String,
    val reason: String
)

class AudioRecorder(private val context: Context) {

    private val sampleRate = 44100
    private val channelConfig = AudioFormat.CHANNEL_IN_MONO
    private val audioFormat = AudioFormat.ENCODING_PCM_16BIT
    private var audioRecord: AudioRecord? = null
    private var isRecording = false

    @SuppressLint("MissingPermission")
    suspend fun recordSustainedVowel(durationSeconds: Double = 3.0): Result<AudioQCResult> = withContext(Dispatchers.IO) {
        val minBufferSize = AudioRecord.getMinBufferSize(sampleRate, channelConfig, audioFormat)
        val bufferSize = maxOf(minBufferSize, sampleRate * 2)
        val audioData = ShortArray(sampleRate * durationSeconds.toInt())

        try {
            audioRecord = AudioRecord(
                MediaRecorder.AudioSource.MIC,
                sampleRate,
                channelConfig,
                audioFormat,
                bufferSize
            )

            if (audioRecord?.state != AudioRecord.STATE_INITIALIZED) {
                return@withContext Result.failure(IllegalStateException("AudioRecord initialization failed"))
            }

            audioRecord?.startRecording()
            isRecording = true

            var totalShortsRead = 0
            val readBuffer = ShortArray(1024)

            val startTime = System.currentTimeMillis()
            val targetTimeMs = (durationSeconds * 1000).toLong()

            while (isRecording && (System.currentTimeMillis() - startTime) < targetTimeMs) {
                val read = audioRecord?.read(readBuffer, 0, readBuffer.size) ?: 0
                if (read > 0) {
                    for (i in 0 until read) {
                        if (totalShortsRead < audioData.size) {
                            audioData[totalShortsRead] = readBuffer[i]
                            totalShortsRead++
                        }
                    }
                }
            }

            audioRecord?.stop()
            audioRecord?.release()
            audioRecord = null
            isRecording = false

            // Perform Audio Quality Control (RMS & Clipping)
            val qcResult = evaluateAudioQuality(audioData, totalShortsRead)
            
            // Explicit Privacy Directive: Zero out and release PCM audio data post-QC
            audioData.fill(0)

            Result.success(qcResult)
        } catch (e: Exception) {
            audioRecord?.release()
            audioRecord = null
            isRecording = false
            Result.failure(e)
        }
    }

    private fun evaluateAudioQuality(shorts: ShortArray, totalRead: Int): AudioQCResult {
        if (totalRead == 0) {
            return AudioQCResult(
                isValid = false,
                rmsEnergy = 0.0,
                clippingRatio = 0.0,
                sampleCount = 0,
                safetyState = "UNABLE_TO_ASSESS",
                reason = "Silent audio detected (RMS < 0.01). Speak louder into microphone."
            )
        }

        var sumSquares = 0.0
        var clippedCount = 0
        val maxAmp = 32767.0

        for (i in 0 until totalRead) {
            val normalizedSample = shorts[i] / maxAmp
            sumSquares += normalizedSample * normalizedSample
            if (kotlin.math.abs(shorts[i].toInt()) >= 32000) {
                clippedCount++
            }
        }

        val rms = sqrt(sumSquares / totalRead)
        val clippingRatio = clippedCount.toDouble() / totalRead

        return when {
            clippingRatio > 0.01 -> AudioQCResult(
                isValid = false,
                rmsEnergy = rms,
                clippingRatio = clippingRatio,
                sampleCount = totalRead,
                safetyState = "UNABLE_TO_ASSESS",
                reason = "Audio distortion/clipping detected (> 1%). Speak further from mic."
            )
            rms < 0.01 -> AudioQCResult(
                isValid = false,
                rmsEnergy = rms,
                clippingRatio = clippingRatio,
                sampleCount = totalRead,
                safetyState = "UNABLE_TO_ASSESS",
                reason = "Silent audio detected (RMS < 0.01). Speak louder into microphone."
            )
            else -> AudioQCResult(
                isValid = true,
                rmsEnergy = rms,
                clippingRatio = clippingRatio,
                sampleCount = totalRead,
                safetyState = "VALID_RESULT",
                reason = "High acoustic signal quality."
            )
        }
    }

    fun stopRecording() {
        isRecording = false
    }
}
