#!/bin/sh
set -eu
mkdir -p out
adb shell pm list packages -3 > out/packages.txt
adb shell dumpsys activity activities > out/activity.txt
adb shell getprop ro.product.model > out/model.txt
adb exec-out screencap -p > out/initial.png
adb shell uiautomator dump /sdcard/la_device_inventory.xml > out/ui-dump.log 2>&1 || true
adb pull /sdcard/la_device_inventory.xml out/initial-ui.xml > out/ui-pull.log 2>&1 || true
printf 'Read-only LA device inventory complete. No applications launched or modified.\n'
