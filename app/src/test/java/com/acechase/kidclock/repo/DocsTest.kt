package com.acechase.kidclock.repo

import com.acechase.kidclock.alarm.BootReceiver
import com.acechase.kidclock.faces.ClockFace
import com.acechase.kidclock.holiday.Holiday
import com.acechase.kidclock.looks.LookCatalog
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** README.md is the public project page; whatever it counts, names or links to has to be true. */
class DocsTest {
    private val readme = Repo.readme.replace(Regex("\\s+"), " ")

    @Test
    fun readmeCountsAndNamesEveryBackgroundAndLook() {
        assertTrue("README should say \"${words(ClockFace.COUNT)} swipeable backgrounds\"", readme.contains("${words(ClockFace.COUNT)} swipeable backgrounds"))
        assertTrue("README should say \"${words(LookCatalog.count)} **looks**\"", readme.contains("${words(LookCatalog.count)} **looks**"))
        for (name in ClockFace.NAMES + LookCatalog.names) assertTrue("README does not mention **$name**", readme.contains("**$name**"))
        for (h in Holiday.values()) assertTrue("README does not mention ${h.title}", readme.contains(h.title))
    }

    @Test
    fun everyFileTheDocsPointToExists() {
        for (doc in listOf("README.md", "FONTS.md")) {
            val text = Repo.text(doc)
            val links = Regex("]\\(([^)#:]+)\\)").findAll(text).map { it.groupValues[1] }
            for (l in links) assertTrue("$doc links to $l, which does not exist", Repo.file(l).exists())
            val paths = Regex("(?<![\\w~/.-])[\\w./-]+\\.(kt|sh|json|md)\\b").findAll(text).map { it.value }
            for (p in paths) assertTrue("$doc mentions $p, which does not exist", listOf("", "tools/", "${Repo.SRC}/").any { Repo.file(it + p).exists() })
        }
    }

    @Test
    fun theAdbHooksInScriptsAndDocsAreTheOnesTheReceiverAnswers() {
        val answered = BootReceiver::class.java.declaredFields.filter { it.name.startsWith("ACTION_TEST_") }
            .map { (it.apply { isAccessible = true }.get(null) as String).substringAfterLast('.') }.toSet()
        fun used(s: String) = Regex("\\bTEST_[A-Z]+\\b").findAll(s).map { it.value }.toSet()
        assertEquals("every hook has a script, and every script's hook exists", answered, Repo.scripts.values.flatMap { used(it) }.toSet())
        assertTrue("README names a hook the app does not answer", answered.containsAll(used(Repo.readme)))
    }

    @Test
    fun theDesignScriptListsWhatTheCodeHas() {
        val run = ProcessBuilder(Repo.file("tools/test-design.sh").path).redirectErrorStream(true).start()
        val out = run.inputStream.bufferedReader().readText().trim().lines()
        fun numbered(names: List<String>) = names.mapIndexed { i, n -> "  $i $n" }
        assertEquals(listOf("faces:") + numbered(ClockFace.NAMES) + "looks:" + numbered(LookCatalog.names), out)
    }

    /** With two Portals attached, deploy.sh --set-home must not install on one and leave the kiosk script unable to choose. */
    @Test
    fun plainAdbTalksToTheChosenPortal() {
        val run = ProcessBuilder("bash", "-c", ". tools/env.sh; echo \"\$ANDROID_SERIAL\"").directory(Repo.root).redirectErrorStream(true)
        run.environment().apply { put("PORTAL_SERIAL", "KIDS-ROOM"); remove("ANDROID_SERIAL") }
        assertEquals("KIDS-ROOM", run.start().inputStream.bufferedReader().readText().trim().lines().last())
    }

    /** "Sixteen", "Twenty-four". */
    private fun words(n: Int): String {
        val ones = listOf("", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen",
            "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen")
        val tens = listOf("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
        val s = if (n < 20) ones[n] else tens[n / 10] + if (n % 10 > 0) "-" + ones[n % 10] else ""
        return s.replaceFirstChar { it.uppercase() }
    }
}
