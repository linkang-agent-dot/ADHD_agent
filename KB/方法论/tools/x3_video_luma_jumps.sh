#!/usr/bin/env bash
# 用途：审片交用户前，快速找视频里的亮度/色调突变点（切点偏色、图片定格偏色）。
# 用法：bash x3_video_luma_jumps.sh <video.mp4> [阈值=2.5]
# 原理：ffmpeg signalstats 按 10fps 取每帧平均亮度 YAVG，相邻帧差超过阈值即报 JUMP。
# 来源：11-11 leader 7f 抓出阿米娜 14.3/18.1s 定格偏色、星璃 28.2s 切点偏亮。
f="$1"; th="${2:-2.5}"
ffmpeg -loglevel error -i "$f" -vf "fps=10,scale=64:-1,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - 2>/dev/null \
 | awk '/pts_time/{split($0,a,"pts_time:");t=a[2]} /YAVG/{split($0,b,"=");printf "%.1f %s\n", t, b[2]}' \
 | awk -v th="$th" 'NR>1{d=$2-p; if(d>th||d<-th) printf "JUMP at %ss  Y %.1f -> %.1f\n",$1,p,$2} {p=$2}'
