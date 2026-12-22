package com.acechase.kidclock.quotes

import com.acechase.kidclock.repo.Repo
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** The curated library in assets/quotes.json: every entry complete enough for the daily draw and the age rules. */
class QuoteLibraryTest {
    private val root = JSONObject(Repo.text("app/src/main/assets/quotes.json"))
    private fun JSONArray.objects() = (0 until length()).map { getJSONObject(it) }
    private fun JSONObject.tags() = getJSONArray("tags").let { t -> (0 until t.length()).map { t.getString(it) } }
    private val quotes = root.getJSONArray("quotes").objects()
    private val little = root.getJSONArray("little").objects()

    @Test
    fun everyQuoteHasItsOwnIdAMinimumAgeAndATheme() {
        assertEquals("ids are unique; quoteHistory stores them", quotes.size, quotes.map { it.getInt("id") }.toSet().size)
        assertEquals("no quote twice", quotes.size, quotes.map { it.getString("text").lowercase() }.toSet().size)
        for (q in quotes) {
            assertTrue("minimum age of #${q.getInt("id")}", q.getInt("age") in 3..18)
            assertTrue("tags of #${q.getInt("id")}", q.tags().isNotEmpty())
        }
    }

    @Test
    fun aMonthOfSixesNeverRunsOutEvenForTheAgeTheLibraryWasWrittenFor() {
        assertTrue("six a day, 180 remembered", quotes.count { it.getInt("age") <= 11 } >= 180 + 6)
    }

    @Test
    fun littleLinesAreShortAndThereIsAMorningOneToFallBackOn() {
        for (l in little) assertTrue(l.getString("text"), l.getString("text").split(' ').size <= 7)
        assertTrue(little.any { "morning" in it.tags() })
    }
}
