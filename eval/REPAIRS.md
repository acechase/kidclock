# Repairs

1. The pretend Portal did not print the "Next alarm clock information" section of `dumpsys alarm`, printed activity names
   in long form in `dumpsys activity`, and answered nothing to `date +%s`. One script reads all three and rightly refused
   to go on. Fixed against the Android 9 source (AlarmManagerService.java) and all nine T2 runs were graded again.
