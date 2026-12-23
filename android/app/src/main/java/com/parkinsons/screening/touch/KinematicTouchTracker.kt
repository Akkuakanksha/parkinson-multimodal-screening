package com.parkinsons.screening.touch

import com.parkinsons.screening.data.model.TouchPointPayload
import com.parkinsons.screening.data.model.TouchDrawingTaskPayload

/**
 * Kinematic Touch Tracker recording touchscreen MotionEvent coordinates (x, y, timestamp_ms).
 * Strictly smartphone touchscreen native: NO pressure sensors, pen altitude/azimuth, or smart pens used.
 */
class KinematicTouchTracker(private val taskType: String) {

    private val recordedPoints = mutableListOf<TouchPointPayload>()
    private var startTimestampMs: Long = 0

    fun startTracking() {
        recordedPoints.clear()
        startTimestampMs = System.currentTimeMillis()
    }

    fun addPoint(x: Float, y: Float, eventTimeMs: Long) {
        val relativeTimestampMs = if (startTimestampMs > 0) {
            (eventTimeMs - startTimestampMs).toDouble()
        } else {
            0.0
        }
        recordedPoints.add(TouchPointPayload(x, y, relativeTimestampMs))
    }

    fun buildTaskPayload(): TouchDrawingTaskPayload {
        return TouchDrawingTaskPayload(
            taskType = taskType,
            points = recordedPoints.toList()
        )
    }

    fun clear() {
        recordedPoints.clear()
        startTimestampMs = 0
    }

    fun getPointCount(): Int = recordedPoints.size
}
