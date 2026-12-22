package com.acechase.kidclock.repo

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** A bundled typeface is a file, a download line, a Fonts.kt property, a licence row and a design that uses it, or it is none of them. */
class FontsTest {
    private val files = Repo.file("app/src/main/res/font").listFiles()!!.map { it.name }.toSortedSet()
    /** resource name to family, from tools/fetch-fonts.sh. */
    private val fetched = Regex("(?m)^([a-z0-9_]+)\\|([^:\\n]+)").findAll(Repo.text("tools/fetch-fonts.sh"))
        .associate { it.groupValues[1] to it.groupValues[2].replace('+', ' ') }
    /** property name to resource name, from looks/Fonts.kt. */
    private val loaded = Regex("val (\\w+): Typeface by lazy \\{ load\\(R\\.font\\.(\\w+)\\)").findAll(Repo.sources.getValue("looks/Fonts.kt"))
        .associate { it.groupValues[1] to it.groupValues[2] }

    @Test
    fun filesDownloadsAndPropertiesAgree() {
        assertEquals("tools/fetch-fonts.sh vs res/font", files, fetched.keys.map { "$it.ttf" }.toSortedSet())
        assertEquals("looks/Fonts.kt vs res/font", files, loaded.values.map { "$it.ttf" }.toSortedSet())
    }

    @Test
    fun everyFontIsCreditedUnderItsOwnFamilyInFontsMd() {
        val rows = Regex("(?m)^\\| `([^`]+)` \\| ([^|]+?) \\|").findAll(Repo.text("FONTS.md")).associate { it.groupValues[1] to it.groupValues[2] }
        assertEquals("FONTS.md rows vs res/font", files, rows.keys.toSortedSet())
        for ((name, family) in fetched) assertTrue("FONTS.md credits $name.ttf as ${rows["$name.ttf"]}, not $family", rows.getValue("$name.ttf").startsWith(family))
    }

    @Test
    fun everyFontIsDrawnWithSomewhereAndOnlyLoadedThroughFonts() {
        val rest = Repo.sources - "looks/Fonts.kt"
        for (p in loaded.keys) assertTrue("Fonts.$p is bundled but no design uses it", rest.values.any { Regex("\\b(fonts|f)\\.$p\\b").containsMatchIn(it) })
        assertEquals("load fonts through looks/Fonts.kt", setOf("looks/Fonts.kt"), Repo.sourcesMatching(Regex("R\\.font\\.")))
    }
}
