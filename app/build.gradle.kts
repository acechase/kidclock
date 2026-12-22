plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.acechase.kidclock"
    compileSdk = 34
    buildToolsVersion = "36.0.0"

    defaultConfig {
        applicationId = "com.acechase.kidclock"
        minSdk = 28
        targetSdk = 28
        versionCode = 16
        versionName = "0.7.2"
        ndk { abiFilters += listOf("arm64-v8a") }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    // The Vosk model is shipped uncompressed so it can be streamed out of the APK quickly.
    androidResources { noCompress += listOf("fst", "mdl", "ie", "mat", "dubm", "stats", "int", "conf", "txt") }
    packaging { jniLibs.useLegacyPackaging = true }
    testOptions { unitTests.isIncludeAndroidResources = true }
    // CI runs lintDebug to keep the app within Android 9. It cannot run against the SDK that ships with Unity,
    // whose oddly named android-37.0 platform folder crashes it, so release builds skip it.
    lint { checkReleaseBuilds = false; abortOnError = true; checkOnly += "NewApi" }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.alphacephei:vosk-android:0.3.47")
    implementation("net.java.dev.jna:jna:5.13.0@aar")

    testImplementation("junit:junit:4.13.2")
    // Real org.json for JVM unit tests; android.jar only has stubs.
    testImplementation("org.json:json:20240303")
    // Draws the looks and backgrounds for real on the JVM (looks/DesignRenderTest).
    testImplementation("org.robolectric:robolectric:4.14.1")
}

// The tests in repo/ read these, so a change to any of them has to run the tests again.
tasks.withType<Test>().configureEach {
    inputs.files(rootProject.files("README.md", "FONTS.md"), rootProject.fileTree("tools"), fileTree("src/main"), "build.gradle.kts")
        .withPathSensitivity(PathSensitivity.RELATIVE)
}
