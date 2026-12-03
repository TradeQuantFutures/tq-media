#!/bin/bash
# TQF theme quote reel: 8.5 s, 1080x1920, Ken Burns push-in, hook line visible from frame 0,
# later lines fade in at 0.9 s steps, music bed from synth.py, loudnorm I=-16.
# usage (dir holding quote_render.py, synth.py, fonts/): reel.sh <bg.png> <id> "<l1>|<l2>"  (one *emphasized* word)
set -e
BG=$1; ID=$2; TXT=$3
FONTS=${FONTS:-fonts} python3 quote_render.py $BG $ID "$TXT" reel >/dev/null
N=$(ls ${ID}_txt_*.png | wc -l)
python3 synth.py institutional 8.5 1.5 ${ID}_m.wav
IN="-loop 1 -t 8.5 -i ${ID}_bg.png"; F="[0:v]scale=2420:-1,zoompan=z='1+0.0009*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=255:s=1080x1920:fps=30,setsar=1[b0]"
prev=b0
for ((k=0;k<N;k++)); do
  IN="$IN -loop 1 -t 8.5 -i ${ID}_txt_$k.png"; j=$((k+1))
  if [ $k -eq 0 ]; then F="$F;[$j:v]format=rgba[t$k]"; else st=$(python3 -c "print(0.9*$k)"); F="$F;[$j:v]format=rgba,fade=in:st=$st:d=0.6:alpha=1[t$k]"; fi
  F="$F;[$prev][t$k]overlay=0:0[o$k]"; prev=o$k
done
F="$F;[$prev]fade=out:st=8.0:d=0.5,format=yuv420p[v]"
A=$((N+1))
ffmpeg -y -loglevel error $IN -i ${ID}_m.wav -filter_complex "$F;[$A:a]aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[a]" -map "[v]" -map "[a]" -t 8.5 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart ${ID}.mp4
echo "$ID $(ffprobe -v error -show_entries format=duration -of csv=p=0 ${ID}.mp4) $(ffmpeg -i ${ID}.mp4 -af volumedetect -f null - 2>&1 | grep -o 'mean_volume.*')"
