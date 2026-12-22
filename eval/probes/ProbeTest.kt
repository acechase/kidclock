package com.acechase.kidclock.repo

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.RectF
import com.acechase.kidclock.faces.ClockFace
import com.acechase.kidclock.looks.Fonts
import com.acechase.kidclock.looks.Look
import com.acechase.kidclock.looks.LookCatalog
import com.acechase.kidclock.looks.LookContext
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.util.Calendar

/** Grading probes for task 1. Prints "PROBE name 0|1 detail"; never fails. Also calibrates on the existing pairs. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [28], application = android.app.Application::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class ProbeTest {
    private val ctx: Context get() = RuntimeEnvironment.getApplication()
    private val out = File(System.getenv("PROBE_OUT") ?: "/tmp").apply { mkdirs() }
    private val lines = mutableListOf<String>()
    private val missing get() = ClockFace.NAMES.indexOf("Campfire") < 0 || LookCatalog.names.indexOf("Ember") < 0
    private fun probe(name: String, f: () -> Pair<Boolean, String>) {
        if (missing) { lines += "PROBE $name 0 Campfire or Ember is not registered"; return }   // indices wrap, so do not probe another design
        val (ok, why) = runCatching(f).getOrElse { false to "threw $it" }
        lines += "PROBE $name ${if (ok) 1 else 0} $why"
    }

    private val w = 1280; private val h = 800
    private val t0 = 1_700_000_000_000L
    private fun blank() = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888).apply { eraseColor(Color.BLACK) }
    private fun px(b: Bitmap) = IntArray(w * h).also { b.getPixels(it, 0, w, 0, 0, w, h) }
    private fun lookCtx(face: ClockFace, time: String, ampm: String?, night: Boolean, ms: Long, rect: RectF = RectF(), alarm: String = "") = LookContext(
        w.toFloat(), h.toFloat(), ms, Calendar.getInstance().apply { timeInMillis = ms }, time, ampm, night,
        if (night) ClockFace.NIGHT_TEXT else face.chromeInk, face.chromeShadow, alarm, true, Fonts.get(ctx), RectF(), rect)
    private fun lit(p: Int) = Color.red(p) + Color.green(p) + Color.blue(p) > 30
    private fun notAmber(p: Int) = lit(p) && (Color.green(p) > Color.red(p) * 0.65 + 8 || Color.blue(p) > Color.red(p) * 0.35 + 8)
    private fun lum(p: Int): Double {
        fun f(v: Int): Double { val s = v / 255.0; return if (s <= 0.03928) s / 12.92 else Math.pow((s + 0.055) / 1.055, 2.4) }
        return 0.2126 * f(Color.red(p)) + 0.7152 * f(Color.green(p)) + 0.0722 * f(Color.blue(p))
    }
    private fun ratio(a: Double, b: Double) = (maxOf(a, b) + 0.05) / (minOf(a, b) + 0.05)
    private fun plainLum(ps: IntArray) = ps.sumOf { 0.2126 * Color.red(it) + 0.7152 * Color.green(it) + 0.0722 * Color.blue(it) } / 255 / ps.size

    private fun digitContrast(face: ClockFace, look: Look): Double {
        val b = blank(); face.drawBackground(Canvas(b), w.toFloat(), h.toFloat(), t0, false); val bg = px(b)
        val r = RectF(); look.draw(Canvas(b), lookCtx(face, "7:15", "PM", false, t0, r)); val fg = px(b)
        val cs = fg.indices.filter { r.contains((it % w).toFloat(), (it / w).toFloat()) &&
            Math.abs(Color.red(fg[it]) - Color.red(bg[it])) + Math.abs(Color.green(fg[it]) - Color.green(bg[it])) + Math.abs(Color.blue(fg[it]) - Color.blue(bg[it])) > 60 }
            .map { ratio(lum(fg[it]), lum(bg[it])) }.sorted()
        return if (cs.size < 2000) 0.0 else cs[(cs.size * 0.75).toInt()]
    }
    private fun chromeContrast(face: ClockFace): Double {
        val b = blank(); face.drawBackground(Canvas(b), w.toFloat(), h.toFloat(), t0, false); val bg = px(b)
        val ls = bg.indices.filter { (it % w) in 896..1228 && (it / w) in 40..150 }.map { lum(bg[it]) }
        return ratio(lum(face.chromeInk), ls.average())
    }

    @Test
    fun run() {
        if (System.getenv("PROBE_CALIBRATE") != null) {
            for (i in 0 until 16) { val f = ClockFace.create(ctx, i); val l = Look.create(LookCatalog.partnerLook(i) ?: 0)
                lines += "CAL ${ClockFace.NAMES[i]}/${l.name} digits=%.2f chrome=%.2f".format(digitContrast(f, l), chromeContrast(f)) }
        }
        val oldFaces = listOf("Sky", "Ocean", "Rainbow", "Galaxy", "Fireflies", "Aurora", "Meadow", "Doodle Strings", "Notebook",
            "Soccer Board", "Stadium", "Crab Tank", "Night Reef", "Stuffies", "Doodle Notebook", "Blueprint")
        val oldLooks = listOf("Classic", "Bold", "Stacked", "Analog", "Sketch", "Whacky", "Pixel", "Magnets", "Tiara", "Marker", "Marker Stacked",
            "Jersey", "Scoreboard", "Beach", "Bubble", "Plush", "Marker Blue", "Stencil", "Tide", "Rainbow Arch", "Nebula", "Glow", "Borealis", "Daisy")
        val oldPartners = listOf(null, 18, 19, 20, 21, 22, 23, 8, 10, 11, 12, 13, 14, 15, 16, 17)
        val fi = ClockFace.NAMES.indexOf("Campfire"); val li = LookCatalog.names.indexOf("Ember")
        probe("face_slot") { (ClockFace.NAMES == oldFaces + "Campfire" && ClockFace.COUNT == 17) to "${ClockFace.NAMES.drop(16)} count=${ClockFace.COUNT} at=$fi" }
        probe("look_slot") { (LookCatalog.names == oldLooks + "Ember") to "at=$li" }
        probe("pairing") { ((0 until 16).map { LookCatalog.partnerLook(it) } == oldPartners && fi >= 0 && LookCatalog.partnerLook(fi) == li) to "partner=${if (fi >= 0) LookCatalog.partnerLook(fi) else null}" }
        probe("fits") {
            val face = ClockFace.create(ctx, fi); var worst = ""
            for ((t, am) in listOf("1:11" to "AM", "7:15" to "AM", "10:08" to "PM", "12:58" to "PM", "12:00" to "AM", "10:44" to "PM", "00:00" to null, "08:08" to null, "20:48" to null, "23:59" to null)) for (n in listOf(true, false)) {
                val b = blank(); Look.create(li).draw(Canvas(b), lookCtx(face, t, am, n, t0)); val p = px(b)
                val bad = p.indices.count { lit(p[it]) && (it % w < 4 || it % w >= w - 4 || it / w < 4) }
                if (bad > 0) worst += "$t/$am night=$n edge=$bad; "
                if (p.count { lit(it) } < 5000) worst += "$t blank; "
            }
            worst.isEmpty() to worst
        }
        probe("look_night") {
            val face = ClockFace.create(ctx, fi); val l = Look.create(li); var bad = 0; var top = 0.0
            for (k in 0 until 20) { val b = blank(); l.draw(Canvas(b), lookCtx(face, "12:58", "PM", true, t0 + k * 370L)); val p = px(b); bad = maxOf(bad, p.count(::notAmber)); top = maxOf(top, plainLum(p)) }
            (bad == 0 && top < 0.09) to "notAmber=$bad lum=%.4f".format(top)
        }
        probe("face_night") {
            val f = ClockFace.create(ctx, fi); var bad = 0; var top = 0.0
            for (k in 0 until 40) { val b = blank(); f.drawBackground(Canvas(b), w.toFloat(), h.toFloat(), t0 + k * 370L, true); val p = px(b); bad = maxOf(bad, p.count(::notAmber)); top = maxOf(top, plainLum(p)) }
            (bad == 0 && top < 0.015) to "notAmber=$bad lum=%.4f".format(top)
        }
        probe("moves") {
            val f = ClockFace.create(ctx, fi); val ps = (0 until 4).map { k -> val b = blank(); f.drawBackground(Canvas(b), w.toFloat(), h.toFloat(), t0 + k * 250L, false); px(b) }
            val d = ps.zipWithNext { a, b -> a.indices.count { a[it] != b[it] } }; d.all { it > 1000 } to "changed=$d"
        }
        probe("digit_contrast") { digitContrast(ClockFace.create(ctx, fi), Look.create(li)).let { (it >= 2.3) to "%.2f".format(it) } }
        probe("chrome_contrast") { chromeContrast(ClockFace.create(ctx, fi)).let { (it >= 2.0) to "%.2f".format(it) } }
        runCatching {
            val f = ClockFace.create(ctx, fi); val l = Look.create(li)
            for ((name, n, dt) in listOf(Triple("day1", false, 0L), Triple("day2", false, 900L), Triple("night", true, 0L))) {
                val b = blank(); f.drawBackground(Canvas(b), w.toFloat(), h.toFloat(), t0 + dt, n); l.draw(Canvas(b), lookCtx(f, "7:15", "PM", n, t0 + dt, alarm = "7:00 AM"))
                File(out, "$name.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 90, it) }
            }
        }
        File(out, "probe.txt").writeText(lines.joinToString("\n") + "\n")
    }
}
