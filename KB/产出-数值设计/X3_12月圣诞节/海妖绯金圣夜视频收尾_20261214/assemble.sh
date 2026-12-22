#!/bin/bash
# usage: assemble.sh name gen.mp4 target_first.png speed
set -e
W=E:/kraken_fix; n=$1; gen=$2; tgt=$3; sp=$4
src=$W/src/video_siren_xmas_asteria_crimson_$n.mp4
out=$W/out/video_siren_xmas_asteria_crimson_$n.mp4; mkdir -p $W/out $W/tmp
# transition: drop gen's first frame, upscale, retime
ffmpeg -v error -y -i $gen -an -vf "trim=start_frame=1,setpts=(PTS-STARTPTS)/$sp,fps=24,scale=1080:1080:flags=lanczos,format=yuv420p" -c:v libx264 -crf 12 $W/tmp/${n}_tr.mp4
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $W/tmp/${n}_tr.mp4)
# blend last 0.3s of transition into exact target still
ffmpeg -v error -y -i $W/tmp/${n}_tr.mp4 -loop 1 -t $d -r 24 -i $tgt -filter_complex "[1:v]scale=1080:1080,format=yuv420p,setsar=1[s];[0:v]setsar=1[a];[a][s]blend=all_expr='A*(1-clip((T-($d-0.33))/0.30,0,1))+B*clip((T-($d-0.33))/0.30,0,1)'[b]" -map "[b]" -c:v libx264 -crf 12 $W/tmp/${n}_tr2.mp4
# concat original + transition
ffmpeg -v error -y -i $src -i $W/tmp/${n}_tr2.mp4 -filter_complex "[0:v]setsar=1[a];[1:v]setsar=1[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p" -an -c:v libx264 -profile:v high -level 4.0 -pix_fmt yuv420p -r 24 -b:v 2150k -maxrate 3000k -bufsize 4300k -movflags +faststart $out
ffprobe -v error -select_streams v -show_entries stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,bit_rate,nb_frames -show_entries format=duration -of csv=p=0 $out | tr '\n' ' '; echo
