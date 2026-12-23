package com.parkinsons.screening.audio

import android.annotation.SuppressLint
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import java.io.ByteArrayOutputStream

/**
 * Native Android AudioRecord contract capturing 16-bit PCM 44.1 kHz uncompressed mono audio.
 * Standard smartphone microphone capture requiring NO external hardware.
 */
class VoiceRecorder {

    companion object {
        const val SAMPLE_RATE_HZ = 44100
        const val CHANNEL_CONFIG = AudioFormat.CHANNEL_IN_MONO
        const val AUDIO_FORMAT = AudioFormat.ENCODING_PCM_16BIT
    }

    private var audioRecord: AudioRecord? = null
    private var isRecording = false
    private val pcmOutputStream = ByteArrayOutputStream()

    fun getMinBufferSize(): Int {
        return AudioRecord.getMinBufferSize(SAMPLE_RATE_HZ, CHANNEL_CONFIG, AUDIO_FORMAT)
    }

    @SuppressLint("MissingPermission")
    fun startRecording(): Boolean {
        val bufferSize = getMinBufferSize()
        if (bufferSize == AudioRecord.ERROR || bufferSize == AudioRecord.ERROR_BAD_VALUE) {
            return false
        }

        audioRecord = AudioRecord(
            MediaRecorder.AudioSource.MIC,
            SAMPLE_RATE_HZ,
            CHANNEL_CONFIG,
            AUDIO_FORMAT,
            bufferSize * 2
        )

        if (audioRecord?.state != AudioRecord.STATE_INITIALIZED) {
            return false
        }

        pcmOutputStream.reset()
        audioRecord?.startRecording()
        isRecording = true
        return true
    }

    fun stopRecording(): ByteArray {
        isRecording = false
        audioRecord?.stop()
        audioRecord?.release()
        audioRecord = null
        return pcmOutputStream.toByteArray()
    }

    fun isRecording(): Boolean = isRecording
}
