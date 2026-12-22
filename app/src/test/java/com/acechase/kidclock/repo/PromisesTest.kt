package com.acechase.kidclock.repo

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** What README.md promises a parent about the app: no accounts, no camera, one use of the network, one of the microphone. */
class PromisesTest {
    private val manifest = Repo.text("app/src/main/AndroidManifest.xml")
    private val gradle = Repo.text("app/build.gradle.kts")

    @Test
    fun theAppAsksForNothingBeyondTheseSevenPermissions() {
        val asked = Regex("uses-permission android:name=\"android\\.permission\\.(\\w+)\"").findAll(manifest).map { it.groupValues[1] }.toSet()
        assertEquals(setOf("RECORD_AUDIO", "RECEIVE_BOOT_COMPLETED", "WAKE_LOCK", "VIBRATE", "INTERNET", "ACCESS_NETWORK_STATE", "DISABLE_KEYGUARD"), asked)
    }

    @Test
    fun onlyTheWeatherTouchesTheNetwork() {
        val network = Regex("java\\.net\\.|HttpURLConnection|okhttp|retrofit|WebView|DownloadManager|Socket\\(")
        val users = Repo.sourcesMatching(network)
        assertTrue("network code outside weather/: $users", users.all { it.startsWith("weather/") })
    }

    @Test
    fun theMicrophoneIsOpenedOnlyByTheRingScreenAndTheGentleWakeUp() {
        assertEquals(setOf("voice/VoiceCommandListener.kt"), Repo.sourcesMatching(Regex("SpeechService\\(|AudioRecord|MediaRecorder")))
        assertEquals(setOf("alarm/RingActivity.kt", "ClockActivity.kt"), Repo.sourcesMatching(Regex("(?<!class )VoiceCommandListener\\(")))
    }

    @Test
    fun thereAreNoPlayServicesAndNoAudioFiles() {
        assertFalse("no Google Play Services or Firebase", Regex("com\\.google\\.(android\\.gms|firebase)").containsMatchIn(gradle))
        val audio = Repo.file("app/src/main").walkTopDown().filter { it.extension.lowercase() in setOf("mp3", "ogg", "wav", "m4a", "flac", "aac", "mid") }.toList()
        assertTrue("sounds are synthesized (alarm/Synth.kt), not shipped: $audio", audio.isEmpty())
    }

    /** The Portal's keys only move the media stream, so one class pins the alarm stream and puts it back. */
    @Test
    fun onlyTheAlarmPlayerTouchesTheAlarmStream() {
        assertEquals(setOf("alarm/AlarmSoundPlayer.kt"), Repo.sourcesMatching(Regex("setStreamVolume|adjustStreamVolume|adjustVolume|AudioTrack\\.Builder|MediaPlayer|SoundPool|RingtoneManager")))
    }

    /** The Portal is stuck on Android 9; with minSdk 28, `./gradlew lintDebug` (NewApi) rejects anything newer. */
    @Test
    fun theAppIsBuiltForThePortalsAndroid9() {
        for (key in listOf("minSdk", "targetSdk")) assertEquals(key, "28", Regex("$key = (\\d+)").find(gradle)!!.groupValues[1])
        assertTrue("lint must keep checking NewApi and fail on it", gradle.contains("abortOnError = true") && gradle.contains("checkOnly += \"NewApi\""))
    }
}
