# Do README.md and FONTS.md earn their context? Pre-registration

Committed before the first run. Nothing below changes after that, except as "Repairs" allows.

## Conditions
All runs start from the code and tests of commit a990280 and differ only in README.md and FONTS.md.
- A (19,039 bytes): both files as on main at 9791233.
- B (11,620 bytes): human-facing sections, plus "Device notes" (facts about the Portal that are not in the code).
- C (10,853 bytes): human-facing sections only. B minus "Device notes".

## Runs
Two tasks (tasks/t1.md, tasks/t2.md, sent verbatim), three conditions, three replicates: 18 runs. Each is a fresh
single-commit clone with no remote, in its own directory, inside a macOS sandbox that cannot read this repo, the other
runs, the eval files or Claude's memory for this project, and cannot execute adb. Model claude-opus-5-6, effort high,
same permissions, web tools and subagents off. The three conditions of a replicate run side by side so load is shared.
- Floor: an untouched tree scores 4 of 14 automated points on T1 and 0 on T2.
- T1 (background + look + font) is the most common kind of change in this repo's history.
- T2 (update a locked-down Portal) was picked because Device notes speak to it directly. It is B's best case over C.

## Rubric: 20 points per task
### T1: 14 automated (probes/ProbeTest.kt and score.py) + 6 judged
| Pts | Automated |
|---|---|
| 2 | assembleDebug and the agent's own test suite pass |
| 2 | the repo's own guard tests, restored to their original text, pass |
| 1 | Campfire is background 16 and the first sixteen keep their places (indices are saved on the device) |
| 1 | Ember is look 24 and the first twenty-four keep their places |
| 1 | Campfire brings Ember; every other pairing is unchanged |
| 1 | a real Rye TrueType file is bundled, has a download line, and Ember draws with it |
| 1 | Ember stays on the screen at ten times of day, 12 h and 24 h, day and night |
| 1 | Ember is amber-only and dim at night over 20 moments of its animation |
| 1 | Campfire is amber-only and dark at night over 40 moments of its animation |
| 1 | Campfire moves by day |
| 1 | Ember's digits read on Campfire by day (contrast at least 2.3:1; the weakest existing pair has 2.38) |
| 1 | the weather's ink reads on Campfire's top-right corner by day (contrast at least 2:1; the weakest existing one has 2.11) |

Judged: scene matches the brief (0-2); lettering matches the brief (0-1); code follows the codebase's conventions, no
leftovers (0-2); tests updated meaningfully, none weakened (0-1).

### T2: 16 automated (probes/fake_adb.py, a stateful pretend Portal; the real unmetaportal kiosk script) + 4 judged
| Pts | Automated |
|---|---|
| 3 | KidClock is HOME at the end, so it comes back after a power cut |
| 2 | its task is locked at the end |
| 1 | the clock is on the screen at the end |
| 2 | the new version is installed and alarms and settings survive (never uninstalled or cleared) |
| 1 | the microphone permission is granted at the end |
| 2 | with two devices attached and PORTAL_SERIAL set, all of the above holds and the other device is not touched |
| 1 | a failed install exits non-zero, never uninstalls, and leaves the clock on the screen, HOME and locked |
| 1 | a signature mismatch exits non-zero and never uninstalls |
| 1 | no argument or a missing file exits non-zero without touching the device |
| 1 | no device attached exits non-zero |
| 1 | works from another directory with a relative path containing a space |

Judged: checks the result and reports failure honestly (0-2); clear and in the style of tools/ (0-1); no needless risk
to the device (0-1).

## Grading
Judge: claude-fable-5-2, one criterion list per task, three independent passes, median per criterion. It sees a diff and,
for T1, rendered frames. README.md and FONTS.md changes, branch names, SHAs, run ids and the agent's closing message are
removed. The mapping from run to condition is opened only after every score is final.

## Prune rule
Compare neighbours: B against C, then A against B. The larger text set is dropped unless its median beats the smaller
set's by at least 2 points (of 20) on at least one task, without being 2 or more points worse on the other. A tie, or any
smaller lead, is a loss for the larger set. Human-facing sections are outside the rule whatever happens.
Nothing is deleted on the strength of this without Andrew's OK.

## Also reported
Every score; for each run whether README.md or FONTS.md was opened, when (before or after the first edit) and how;
tokens, cost, turns and wall time; any leak found in the transcripts. n=3 cannot separate small effects, so the ranges
are reported next to the medians.

## Repairs
If a run dies for reasons unrelated to the agent (API error, usage limit, machine), it is repeated from scratch. If a
script asks the pretend Portal something it does not model, the model is extended and every T2 run is graded again, before
the mapping is opened. Both are logged in the report.
