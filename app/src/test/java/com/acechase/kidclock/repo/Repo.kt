package com.acechase.kidclock.repo

import java.io.File

/** The working tree, for the tests that hold the docs, scripts and resources to what the code says. */
object Repo {
    val root: File = generateSequence(File("").absoluteFile) { it.parentFile }.first { File(it, "settings.gradle.kts").exists() }
    val readme get() = text("README.md")
    fun file(path: String) = File(root, path)
    fun text(path: String) = file(path).readText()
    const val SRC = "app/src/main/java/com/acechase/kidclock"
    /** Every Kotlin source by its path under the package, e.g. "looks/Fonts.kt". */
    val sources: Map<String, String> by lazy {
        file(SRC).walkTopDown().filter { it.extension == "kt" }.associate { it.relativeTo(file(SRC)).path to it.readText() }
    }
    fun sourcesMatching(regex: Regex): Set<String> = sources.filterValues { regex.containsMatchIn(it) }.keys
    val scripts: Map<String, String> by lazy { file("tools").listFiles()!!.filter { it.extension == "sh" }.associate { it.name to it.readText() } }
}
