# 合成最终片段：左 1080×1920 画面 + 右列上半 540×960 人物遮罩；过渡段裁动作并提速
U="$LOCALAPPDATA/Temp/claude/s/666080045780/scratchpad/v10/up"
D="/c/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/打飞艇_NIKKE版_策划案_20261209/demo_v5/assets/routes/scene10"
mkdir -p "$D"
mk(){ # name out trim_start trim_end speed fps gop
  n=$1; o=$2; ss=$3; to=$4; sp=$5; fr=$6; g=$7
  T=""; [ "$to" != "-" ] && T="trim=start=$ss:end=$to,"
  ffmpeg -v error -y -i "$U/up_${n}_0.mp4" -i "$U/mt_${n}_1.mp4" -filter_complex \
   "[0:v]${T}setpts=(PTS-STARTPTS)/$sp,scale=1080:1920:flags=lanczos,fps=$fr[c];[1:v]${T}setpts=(PTS-STARTPTS)/$sp,crop=iw/2:ih:iw/2:0,scale=540:960,format=gray,pad=540:1920:0:0:black,format=yuv420p,fps=$fr[a];[c][a]hstack=2" \
   -an -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -g $g -movflags +faststart "$D/$o.mp4"
  echo "$o $(ffprobe -v error -count_frames -select_streams v -show_entries stream=width,height,nb_read_frames -of csv=p=0 "$D/$o.mp4") $(du -k "$D/$o.mp4"|cut -f1)KB"
}
mk cover_idle cover 0 - 1 24 120
mk aim_fire fire 0 - 1.6 30 90
mk rise rise 0.04 1.75 4.5 30 4
mk duck duck 0.5 2.45 4.5 30 4
