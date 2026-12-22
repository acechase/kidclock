# KidClock

A fullscreen alarm clock for a converted 2018 Meta Portal (Android 9, API 28, 1280x800 landscape)
living in a kid's room. Native Kotlin, no Play Services, no camera, no accounts, nothing phones home
except an optional weather forecast.

It exists because a Portal freed by [unmetaportal](https://github.com/fcjr/unmetaportal) is a lovely
always-on screen with a good speaker and a microphone, and no alarm clock app we found treated it that way.
Fork it, or install the APK as-is: see [Install on a Portal](#install-on-a-portal) and the
[project page](https://acechase.github.io/kidclock/).

| | |
|---|---|
| ![Sky face with weather and the quote of the day](docs/screenshots/sky.webp) | ![Night mode: amber digits on black with the red okay-to-wake moon](docs/screenshots/night.webp) |
| ![Gentle wake-up: the sunrise half way up over the hills, the quote card beside it and the I'm awake button](docs/screenshots/gentle-wake.webp) | ![Analog look: a dial over the Sky background with the digital time, date and quote on the right](docs/screenshots/analog.webp) |
| ![Choosing a look: the Sketch look with the Choose a look banner, chevrons and pager dots](docs/screenshots/looks.webp) | ![Magnets look: each digit on its own tilted coloured tile](docs/screenshots/magnets.webp) |
| ![Notebook background with the Marker Stacked look: pink marker digits, doodled hearts and tiaras on a ruled page](docs/screenshots/notebook.webp) | ![Doodle Strings background with the Tiara look: beaded pink strings hung with doodled hearts](docs/screenshots/doodle-strings.webp) |
| ![Halloween design, Witching Hour: copper digits with a witch hat under a moon, bats and a cobweb](docs/screenshots/halloween.webp) | ![Christmas design, Fairy Lights: white serif digits under a string of glowing bulbs, snow and holly](docs/screenshots/christmas.webp) |

## Features
- Sixteen swipeable backgrounds: **Sky** (follows the real time of day: sunrise, day, sunset, stars), **Ocean**,
  **Rainbow**, **Galaxy** (nebula and shooting stars), **Fireflies** (dusk forest; a few stay lit at night), **Aurora**,
  **Meadow** (flowers and butterflies), **Doodle Strings** (beaded pink strings hung with doodled hearts, swaying) and
  **Notebook** (a ruled page covered in doodled hearts), and seven more picked with a 6- and a 9-year-old:
  **Soccer Board** (a coach's tactics whiteboard, doodled round the edge), **Stadium** (floodlights over a night
  pitch), **Crab Tank** (a hermit crab tank with driftwood, a coconut hut and the crab), **Night Reef** (seaweed,
  rising bubbles and a crab under a moon), **Stuffies** (five plush animals who swap places each day and wave now and
  then), **Doodle Notebook** (rockets, tanks, monsters, dinosaurs and robots in marker) and **Blueprint** (white line
  drawings on drafting blue).
- Twenty-four **looks** for the time itself. Every background but Sky brings the look it was drawn for when you swipe
  to it; Sky shows the one you picked yourself. To pick one, hold anywhere on the time or date for a second, then swipe
  sideways and tap to keep: **Classic**, **Bold**, **Stacked** (hour over minutes), **Analog** (a real dial with a
  sweeping second hand, for learning to read clocks), **Sketch** (hand-drawn on a paper scrap), **Whacky** (every digit
  a different font and tilt), **Pixel** (retro game), **Magnets** (fridge tiles), **Tiara** (slim serif digits with a
  tiara on the hour), **Marker** and **Marker Stacked** (pink marker), **Jersey** (navy numerals over a scoreboard
  strip), **Scoreboard** (LED digits), **Beach** (rounded navy digits), **Bubble** (each digit in its own bubble),
  **Plush** (cream digits with a brown outline), **Marker Blue** (blue marker with a green scribble), **Stencil**, and
  six for the skies: **Tide** (digits half under a rolling waterline), **Rainbow Arch** (a rainbow arching up behind
  the digits), **Nebula** (digits in a glowing nebula), **Glow** (firefly yellow-green, with fireflies drifting round),
  **Borealis** (digits filled with rippling aurora) and **Daisy** (leaf-green, with daisies for the colon).
  Every look has an amber night version.
- **Holiday designs**: a special background *and* look for New Year's Eve, Valentine's Day, St. Patrick's Day, Easter,
  the Fourth of July, Halloween, Thanksgiving and Christmas. Each appears on its own three days before the holiday and
  goes away the day after. Swiping away from one keeps your choice until next year; a switch in Settings turns them off.
- **Alarms** by day of the week or one-shot. They survive a reboot, and one missed while the clock was off rings when it
  comes back if it is less than 30 minutes late.
- **Ring screen** dressed for the day's weather, with a big moon for Snooze, a big sun for "I'm up!", and **offline
  voice commands** ("snooze", "stop", "off", "alarm off", "I'm up", "I'm awake"). The microphone is open only while an
  alarm is ringing or a gentle wake-up is waiting.
- **Two-stage mornings**: each alarm can have a *gentle wake-up* some minutes earlier. A soft sound plays once and a
  **sunrise** takes over the screen, brightening the room until the alarm's time, with the **quote of the morning**
  beside the sun. Say "I'm awake" or "I'm up" (or tap the button) and that day's alarm is cancelled.
- **Sounds** made in code, with a Play preview for each: five alarm sounds you could hum that rise gently in volume,
  and five gentle wake-up sounds. Each has its own volume, whatever the volume keys are set to.
- **Night window** (8:30 pm to 6:30 am unless you change it): amber digits on black, a dimmed screen that follows the
  light in the room, and a red **stay-in-bed moon** in the corner. An **Always night** switch keeps the colours all day.
- **Who is this clock for**: tell Settings the ages of the youngest and oldest kid. The quotes suit the oldest, and an
  **Early reader** switch (on by itself while the youngest is under 7) adds picture-first screens: a few easy words over
  the morning quote, what-to-wear pictures on the weather page, and picture buttons when the alarm rings.
- **Quote library**: nearly 300 curated quotes and advice lines, six a day, with no repeats for about a month. Tap the
  quote for the next one.
- **Weather** from Open-Meteo, the only thing in the app that touches the network; everything else works offline, and a
  forecast that has gone stale is hidden. Tap it for a page written for a kid: where the day is going, whether to pack a
  raincoat, what to wear, and the week in a sentence.
- **Alarm details**: tap the next-alarm line for a read-only card about that alarm.
- **Settings** behind a deliberate gesture so stray taps never open them: hold the top-left corner for a second.

## Install on a Portal

You need a Portal that has been through [unmetaportal](https://github.com/fcjr/unmetaportal) (so it runs
plain Android apps and you have adb access) and a computer with `adb`. Nothing here needs root.

1. Download `kidclock-<version>.apk` from the [Releases](https://github.com/acechase/kidclock/releases) page.
2. Install it and grant the microphone (used only while an alarm is ringing or a gentle wake-up
   is waiting, for "snooze" / "stop" / "I'm awake"):
   ```
   adb install -r -g kidclock-<version>.apk
   adb shell pm grant com.acechase.kidclock android.permission.RECORD_AUDIO
   ```
3. Make it the home screen and lock it in with unmetaportal's kiosk script (reversible with its disable script):
   ```
   ~/unmetaportal/tools/portal-kiosk-enable.sh --component com.acechase.kidclock/.ClockActivity --set-home --yes
   adb shell dumpsys deviceidle whitelist +com.acechase.kidclock   # keep the ticker and weather thread out of doze
   ```
4. Hold the top-left corner of the clock for a second to open Settings: add alarms, pick sounds and
   volumes, set the weather location. Swipe left or right to change the background (its matching look comes with
   it); hold the time or date for a second, then swipe, to pick a different look.

The APK bundles the ~68 MB offline speech model, so it is about 80 MB. Builds are signed with the Android
debug key of the machine that built them; to update a Portal from a different machine, uninstall first
(settings are lost) or copy `~/.android/debug.keystore` across.

## Build and deploy
```
tools/fetch-model.sh          # one-time: downloads the ~68 MB Vosk model into app assets (not committed)
tools/deploy.sh               # build, install, grant RECORD_AUDIO, launch
tools/deploy.sh --set-home    # same, then make it HOME + kiosk via ~/unmetaportal/tools/portal-kiosk-enable.sh
./gradlew testDebugUnitTest   # what CI runs
```
Needs JDK 17 and an Android SDK with build-tools 36 and platform 34; `tools/env.sh` finds them. Set `PORTAL_SERIAL` to
choose between several Portals. The `tools/test-*.sh` scripts ring an alarm, open a page or show any design on the Portal.

## Device notes
- Reinstalling a HOME app clears the default HOME; `tools/deploy.sh --set-home` re-applies it.
- Task lock (`am task lock`) does not survive reboot, but the HOME setting does, so the clock still comes up on boot.
- If a freshly installed app dies with "failed to attach" / "No pending application record" in logcat, the 64-bit
  zygote socket in system_server is desynchronized. A normal `adb reboot` fixes it. Never factory reset.
- The Portal's own "Screen Lock code" was a real Android keyguard credential; it was cleared with
  `locksettings clear --old <code>` and the keyguard disabled with `locksettings set-disabled true`.
- The screensaver is disabled on the device (`settings put secure screensaver_enabled 0`) so nothing covers the clock.

## Credits and licence
- Code: MIT, see `LICENSE`.
- Offline speech: [Vosk](https://alphacephei.com/vosk/) and its small English model (Apache 2.0), downloaded by
  `tools/fetch-model.sh` and not committed.
- Weather: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0), no key, called at most every 30 minutes.
- The Portal conversion, kiosk scripts and the know-how about what not to touch on the device:
  [fcjr/unmetaportal](https://github.com/fcjr/unmetaportal).
- Built with Claude Code.
