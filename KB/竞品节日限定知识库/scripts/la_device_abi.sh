#!/bin/sh
set -eu
OUT="out/$AWM_JOB_ID"
mkdir -p "$OUT"
adb shell getprop ro.product.cpu.abilist > "$OUT/abilist.txt"
adb shell getprop ro.product.cpu.abilist32 > "$OUT/abilist32.txt"
adb shell getprop ro.product.cpu.abilist64 > "$OUT/abilist64.txt"
adb shell getprop ro.zygote > "$OUT/zygote.txt"
adb shell uname -m > "$OUT/kernel-arch.txt"
printf 'Read-only ABI query completed; no application started or modified.\n'
