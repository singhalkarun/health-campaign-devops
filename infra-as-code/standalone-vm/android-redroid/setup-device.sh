#!/bin/bash
# Settings that Android in the redroid container loses at each start: test GPS position, screen always on.
# Position: Chibuto, Mozambique. Run after each start of the VM (cron @reboot does this).
A="docker exec ws-scrcpy adb -s emulator-5554"
for i in $(seq 1 60); do [ "$($A shell getprop sys.boot_completed 2>/dev/null | tr -d "\r")" = 1 ] && break; sleep 5; done
$A shell "appops set com.android.shell android:mock_location allow
settings put global stay_on_while_plugged_in 7
settings put system screen_off_timeout 2147483647
cmd location set-location-enabled true
cmd location providers add-test-provider gps --supportsAltitude --supportsSpeed --accuracy 1
cmd location providers set-test-provider-enabled gps true
cmd location providers set-test-provider-location gps --location -24.6867,33.5306 --accuracy 5"
